document.querySelectorAll("a[href='#']").forEach((link) => {
  link.addEventListener("click", (event) => {
    event.preventDefault();
  });
});

const modeButtons = document.querySelectorAll(".mode-btn");

if (modeButtons.length) {
  const modeInput = document.getElementById("mode-input");
  const signupOnlyFields = document.querySelectorAll("[data-signup-only='true']");
  const submitLabel = document.querySelector("[data-submit-label]");

  const applyMode = (mode) => {
    modeButtons.forEach((button) => {
      button.classList.toggle("active", button.dataset.mode === mode);
    });

    signupOnlyFields.forEach((field) => {
      field.classList.toggle("is-hidden", mode === "login");
      const input = field.querySelector("input");
      if (input) {
        input.required = mode === "signup";
      }
    });

    if (submitLabel) {
      submitLabel.textContent = mode === "login" ? "Log in with email" : "Create account";
    }

    if (modeInput) {
      modeInput.value = mode;
    }
  };

  modeButtons.forEach((button) => {
    button.addEventListener("click", () => {
      applyMode(button.dataset.mode || "signup");
    });
  });

  applyMode((modeInput && modeInput.value) || "signup");
}

const onboardingOptions = document.querySelectorAll(".onboarding-option");

if (onboardingOptions.length) {
  const selectedProfileInput = document.getElementById("selected-profile-input");
  const continueButton = document.getElementById("onboarding-continue");

  const selectProfile = (profile) => {
    onboardingOptions.forEach((option) => {
      const active = option.dataset.profile === profile;
      option.classList.toggle("is-selected", active);
      option.setAttribute("aria-pressed", active ? "true" : "false");
    });

    if (selectedProfileInput) {
      selectedProfileInput.value = profile;
    }

    if (continueButton) {
      continueButton.disabled = !profile;
    }
  };

  onboardingOptions.forEach((option) => {
    option.addEventListener("click", () => {
      selectProfile(option.dataset.profile || "");
    });
  });

  selectProfile("");
}
