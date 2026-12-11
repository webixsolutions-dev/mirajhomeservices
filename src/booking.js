const lahoreFormat = new Intl.DateTimeFormat("en-GB", {
  timeZone: "Asia/Karachi", year: "numeric", month: "2-digit", day: "2-digit",
  hour: "2-digit", minute: "2-digit", hourCycle: "h23",
});
const readableDate = new Intl.DateTimeFormat("en-GB", {
  timeZone: "UTC", weekday: "long", day: "numeric", month: "long", year: "numeric",
});
const readableMonth = new Intl.DateTimeFormat("en-GB", { timeZone: "UTC", month: "long", year: "numeric" });
const preferredHours = [9, 10, 11, 12, 13, 14, 15, 16, 17, 18];

function lahoreNow() {
  const parts = Object.fromEntries(lahoreFormat.formatToParts(new Date()).map(({ type, value }) => [type, value]));
  return { date: `${parts.year}-${parts.month}-${parts.day}`, minute: Number(parts.hour) * 60 + Number(parts.minute) };
}

function toDate(key) {
  return new Date(`${key}T00:00:00Z`);
}

function dateKey(date) {
  return date.toISOString().slice(0, 10);
}

function offsetDate(key, offset) {
  const date = toDate(key);
  date.setUTCDate(date.getUTCDate() + offset);
  return dateKey(date);
}

function monthOf(key) {
  return key.slice(0, 7) + "-01";
}

function shiftMonth(month, delta) {
  const date = toDate(month);
  date.setUTCMonth(date.getUTCMonth() + delta);
  return dateKey(date);
}

function hoursFor(key, now = lahoreNow()) {
  if (key < now.date) return [];
  if (key > now.date) return preferredHours;
  return preferredHours.filter(hour => hour * 60 > now.minute);
}

function showHour(hour) {
  return `${hour % 12 || 12}:00 ${hour < 12 ? "AM" : "PM"}`;
}

function radio(form, name) {
  return form.querySelector(`input[name="${name}"]:checked`);
}

function answer(form, name) {
  return form.elements.namedItem(name).value.trim();
}

function phoneDigits(value) {
  return value.replace(/[٠-٩۰-۹]/g, digit => String("٠١٢٣٤٥٦٧٨٩".includes(digit)
    ? "٠١٢٣٤٥٦٧٨٩".indexOf(digit) : "۰۱۲۳۴۵۶۷۸۹".indexOf(digit)));
}

function customerValidation(form) {
  const missing = {
    name: "Enter your full name.",
    phone: "Enter your phone number.",
    area: "Select your Lahore area.",
    other_area: "Enter your Lahore neighbourhood.",
    address: "Enter your Lahore address.",
  };
  for (const [name, prompt] of Object.entries(missing)) {
    const field = form.elements.namedItem(name);
    if (field.disabled) continue;
    const value = field.value.trim();
    field.setCustomValidity("");
    if (!value && field.required) {
      field.setCustomValidity(prompt);
    } else if (name === "phone" && value) {
      const number = phoneDigits(value);
      if (!/^\+?[\d\s().-]+$/.test(number) || !/^\d{7,15}$/.test(number.replace(/\D/g, ""))) {
        field.setCustomValidity("Enter a valid phone number, such as 0300 1234567.");
      }
    }
    if (!field.reportValidity()) return false;
  }
  return true;
}

function mountWizard(form, { validate, stepChanged, getMessage, skipStep = () => false }) {
  const panels = [...form.querySelectorAll("[data-panel]")];
  const stepList = form.querySelector(".wizard-steps");
  const progress = [...stepList.children];
  const error = form.querySelector("[data-wizard-error]");
  const back = form.querySelector("[data-back]");
  const next = form.querySelector("[data-next]");
  const send = form.querySelector("[data-send]");
  const endpoint = new URL(send.href);
  let active = 0;
  next.disabled = false;
  const visibleSteps = () => panels.map((_, index) => index).filter(index => !skipStep(index));

  function setError(message = "") {
    error.textContent = message;
    error.hidden = !message;
  }

  function refreshDraft() {
    if (active !== panels.length - 1) {
      send.href = endpoint.href;
      return;
    }
    const link = new URL(endpoint.href);
    link.searchParams.set("text", getMessage());
    send.href = link.href;
  }

  function setStep(index, focus = true) {
    active = index;
    const route = visibleSteps();
    const position = route.indexOf(index);
    setError();
    stepList.style.setProperty("--wizard-step-count", route.length);
    panels.forEach((panel, i) => {
      const item = progress[i];
      const number = route.indexOf(i);
      panel.hidden = i !== index;
      item.hidden = number === -1;
      item.classList.toggle("is-complete", number >= 0 && number < position);
      if (number >= 0) item.firstElementChild.textContent = number + 1;
      if (i === index) item.setAttribute("aria-current", "step");
      else item.removeAttribute("aria-current");
    });
    back.hidden = position === 0;
    next.hidden = position === route.length - 1;
    send.hidden = !next.hidden;
    stepChanged(index);
    refreshDraft();
    if (focus) {
      panels[index].querySelector("h2").focus({ preventScroll: form.closest("dialog") !== null });
      const scrollRegion = form.querySelector(".wizard-content");
      scrollRegion.scrollTop = 0;
    }
  }

  function adjacentStep(offset) {
    const route = visibleSteps();
    return route[route.indexOf(active) + offset];
  }

  function advance(reportErrors = false) {
    const upcoming = adjacentStep(1);
    const report = reportErrors ? setError : () => {};
    if (upcoming === undefined || !validate(active, { setError: report, setStep })) return false;
    setStep(upcoming);
    return true;
  }

  form.addEventListener("click", event => {
    const choice = event.target;
    if (choice.matches('.wizard-option input[type="radio"]:checked') && panels[active].contains(choice)) {
      advance();
    }
  });

  form.addEventListener("keydown", event => {
    const choice = event.target;
    if ((event.key === " " || event.key === "Enter") &&
        choice.matches('.wizard-option input[type="radio"]') && panels[active].contains(choice)) {
      event.preventDefault();
      choice.checked = true;
      advance();
    }
  });

  form.addEventListener("submit", event => {
    event.preventDefault();
    if (active === panels.length - 1) send.click();
    else advance(true);
  });
  send.addEventListener("click", event => {
    if (!validate(active, { setError, setStep })) {
      event.preventDefault();
      return;
    }
    refreshDraft();
  });
  back.addEventListener("click", () => {
    const previous = adjacentStep(-1);
    if (previous !== undefined) setStep(previous);
  });
  form.addEventListener("input", event => {
    if (event.target.setCustomValidity) event.target.setCustomValidity("");
    setError();
    refreshDraft();
  });
  return { setStep, setError, advance };
}

function mountBooking(dialog) {
  const form = dialog.querySelector("form");
  const calendarMonth = form.querySelector("[data-calendar-month]");
  const dates = form.querySelector("[data-calendar-days]");
  const times = form.querySelector("[data-time-options]");
  const timeHelp = form.querySelector("[data-time-help]");
  const prev = form.querySelector("[data-month-prev]");
  const next = form.querySelector("[data-month-next]");
  const serviceSummary = form.querySelector("[data-book-service-summary]");
  const bookingSummary = form.querySelector("[data-booking-summary]");
  const urgentNote = form.querySelector("[data-urgent-booking]");
  const areaSelect = form.elements.namedItem("area");
  const otherArea = form.querySelector("[data-other-area]");
  const serviceInputs = [...form.querySelectorAll('input[name="booking_service"]')];
  let shownMonth, date, hour, opener;
  const currentService = () => radio(form, "booking_service")?.dataset.label || "";
  const isEmergency = () => radio(form, "booking_service")?.value === "emergency";
  const asap = "Right now / ASAP";

  function setRequired(name, required) {
    const field = form.elements.namedItem(name);
    field.required = required;
    field.setCustomValidity("");
    form.querySelector(`[data-optional-for="${name}"]`).hidden = required;
  }

  function updateOtherArea() {
    otherArea.hidden = areaSelect.value !== "other";
    form.elements.namedItem("other_area").disabled = otherArea.hidden;
    setRequired("other_area", !otherArea.hidden && isEmergency());
  }

  areaSelect.addEventListener("change", updateOtherArea);

  function paintDates(focusKey) {
    const now = lahoreNow();
    const dateMonth = toDate(shownMonth);
    const firstDay = (dateMonth.getUTCDay() + 6) % 7;
    const daysInMonth = toDate(offsetDate(shiftMonth(shownMonth, 1), -1)).getUTCDate();
    calendarMonth.textContent = readableMonth.format(dateMonth);
    prev.disabled = shownMonth <= monthOf(now.date);
    const children = [];
    for (let i = 0; i < firstDay; i++) children.push(document.createElement("span"));

    let preferredFocus = null;
    let firstChoice = null;
    for (let i = 1; i <= daysInMonth; i++) {
      const key = offsetDate(shownMonth, i - 1);
      const button = document.createElement("button");
      button.type = "button";
      button.className = "calendar-date";
      button.textContent = i;
      button.dataset.date = key;
      button.disabled = hoursFor(key, now).length === 0;
      button.tabIndex = -1;
      button.setAttribute("aria-label", readableDate.format(toDate(key)));
      button.setAttribute("aria-pressed", String(date === key));
      if (key === now.date) button.setAttribute("aria-current", "date");
      if (!button.disabled) {
        firstChoice ||= button;
        if (key === (focusKey || date)) preferredFocus = button;
      }
      children.push(button);
    }
    dates.replaceChildren(...children);
    const focus = preferredFocus || firstChoice;
    if (focus) {
      focus.tabIndex = 0;
      if (focusKey) focus.focus();
    }
  }

  function paintTimes() {
    const offered = date ? hoursFor(date) : [];
    timeHelp.textContent = !date ? "Select a date to see times." :
      offered.length ? readableDate.format(toDate(date)) : "Choose another date to see preferred times.";
    const buttons = offered.map(value => {
      const button = document.createElement("button");
      button.type = "button";
      button.className = "time-option";
      button.dataset.hour = value;
      button.textContent = showHour(value);
      button.setAttribute("aria-pressed", String(hour === value));
      return button;
    });
    times.replaceChildren(...buttons);
  }

  const wizard = mountWizard(form, {
    skipStep: step => step === 1 && isEmergency(),
    validate(step, { setError, setStep }) {
      if (step === 0 && !currentService()) {
        setError("Select a service to continue.");
        serviceInputs[0]?.focus();
        return false;
      }
      if (step >= 1 && !isEmergency() && (!date || !hoursFor(date).includes(hour))) {
        if (step > 1) setStep(1);
        const problem = !date ? "Choose a date to continue."
          : hour === null ? "Choose a preferred time to continue."
          : "That time has passed. Choose another date or time.";
        setError(problem);
        return false;
      }
      return step !== 2 || customerValidation(form);
    },
    stepChanged(step) {
      if (step === 1) {
        serviceSummary.textContent = currentService();
        paintDates();
        paintTimes();
      }
      if (step === 2) {
        const urgent = isEmergency();
        urgentNote.hidden = !urgent;
        setRequired("area", urgent);
        setRequired("phone", !urgent);
        setRequired("address", !urgent);
        updateOtherArea();
        const timing = urgent ? asap : `${readableDate.format(toDate(date))} · ${showHour(hour)} PKT`;
        bookingSummary.textContent = `${currentService()} · ${timing}`;
      }
    },
    getMessage() {
      const area = areaSelect.value === "other" ? answer(form, "other_area") : areaSelect.value;
      const phone = phoneDigits(answer(form, "phone"));
      const address = answer(form, "address");
      const request = [
        isEmergency() ? "Hi Miraj Home Services, I need an emergency electrician in Lahore."
          : "Hi Miraj Home Services, I’d like to request a home visit in Lahore.",
        "Service: " + currentService(),
        ...(isEmergency() ? ["Requested time: " + asap] : [
          "Preferred date: " + readableDate.format(toDate(date)),
          "Preferred time: " + showHour(hour) + " PKT",
        ]),
        "Name: " + answer(form, "name"),
        ...(phone ? ["Phone: " + phone] : []),
        ...(area ? ["Area: " + area] : []),
        ...(address ? ["Address: " + address] : []),
      ];
      const note = answer(form, "note");
      if (note) request.push("Note: " + note);
      return request.join("\n");
    },
  });

  dates.addEventListener("click", event => {
    const choice = event.target.closest("[data-date]");
    if (!choice || choice.disabled) return;
    if (date !== choice.dataset.date) {
      date = choice.dataset.date;
      hour = null;
    }
    wizard.setError();
    paintDates(date);
    paintTimes();
  });

  const dayMoves = { ArrowLeft: -1, ArrowRight: 1, ArrowUp: -7, ArrowDown: 7 };
  dates.addEventListener("keydown", event => {
    const choice = event.target.closest("[data-date]");
    if (!choice || !(event.key in dayMoves)) return;
    event.preventDefault();
    const key = offsetDate(choice.dataset.date, dayMoves[event.key]);
    if (!hoursFor(key).length) return;
    shownMonth = monthOf(key);
    paintDates(key);
  });

  times.addEventListener("click", event => {
    const choice = event.target.closest("[data-hour]");
    if (!choice) return;
    hour = Number(choice.dataset.hour);
    if (!wizard.advance()) paintTimes();
  });

  prev.addEventListener("click", () => {
    if (shownMonth <= monthOf(lahoreNow().date)) return;
    shownMonth = shiftMonth(shownMonth, -1);
    paintDates();
    if (prev.disabled) next.focus();
  });
  next.addEventListener("click", () => {
    shownMonth = shiftMonth(shownMonth, 1);
    paintDates();
  });

  function open(trigger, key, { area = "", note = "", skipService = false } = {}) {
    if (dialog.open) return;
    opener = trigger;
    form.reset();
    date = null;
    hour = null;
    shownMonth = monthOf(lahoreNow().date);
    const match = serviceInputs.find(input => input.value === key);
    if (match) match.checked = true;
    form.elements.namedItem("note").value = note;
    form.elements.namedItem("area").value = area;
    dialog.showModal();
    document.body.classList.add("booking-open");
    let firstStep = 0;
    if (match && skipService) firstStep = isEmergency() ? 2 : 1;
    wizard.setStep(firstStep);
  }

  dialog.querySelector("[data-book-close]").addEventListener("click", () => dialog.close());
  dialog.addEventListener("close", () => {
    form.reset();
    form.querySelector("[data-send]").removeAttribute("href");
    document.body.classList.remove("booking-open");
    opener?.focus({ preventScroll: true });
    opener = null;
  });

  document.addEventListener("click", event => {
    const link = event.target.closest("[data-book]");
    if (!link || typeof dialog.showModal !== "function" || event.defaultPrevented ||
        event.button !== 0 || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
    event.preventDefault();
    const key = link.dataset.bookService || document.body.dataset.page;
    open(link, key, { area: link.dataset.bookArea, note: link.dataset.bookNote, skipService: true });
  });

  if (location.pathname === "/book-visit/" && location.hash === "#appointment" && typeof dialog.showModal === "function") {
    const service = new URLSearchParams(location.search).get("service");
    open(document.querySelector("#appointment [data-book]"), service, { skipService: true });
  }

}

const dialog = document.querySelector("#booking-dialog");
mountBooking(dialog);
