/* =========================================================
   PASTURE MANAGEMENT SYSTEM - JavaScript
   ========================================================= */

document.addEventListener("DOMContentLoaded", function () {

    /* ---------------------------------------------------------
       ACTIVE NAVIGATION HIGHLIGHT
       --------------------------------------------------------- */

    var currentPath = window.location.pathname;

    document.querySelectorAll("header nav a").forEach(function (link) {
        var href = link.getAttribute("href");
        if (href && currentPath === href) {
            link.classList.add("active");
        }
    });


    /* ---------------------------------------------------------
       AUTO-DISMISS DJANGO MESSAGES
       --------------------------------------------------------- */

    document.querySelectorAll("main .toast").forEach(function (toast) {
        setTimeout(function () {
            toast.style.animation = "slideOut 0.3s ease forwards";
            setTimeout(function () {
                if (toast.parentNode) {
                    toast.parentNode.removeChild(toast);
                }
            }, 300);
        }, 4000);
    });


    /* ---------------------------------------------------------
       TOAST NOTIFICATIONS
       --------------------------------------------------------- */

    var toastContainer = document.getElementById("toast-container");

    function showToast(message, type) {
        if (!toastContainer) return;

        var toast = document.createElement("div");
        toast.className = "toast toast-" + (type || "success");
        toast.textContent = message;
        toastContainer.appendChild(toast);

        setTimeout(function () {
            toast.style.animation = "slideOut 0.3s ease forwards";
            setTimeout(function () {
                if (toast.parentNode) {
                    toast.parentNode.removeChild(toast);
                }
            }, 300);
        }, 4000);
    }


    /* ---------------------------------------------------------
       CONFIRMATION MODAL
       --------------------------------------------------------- */

    var modal = document.getElementById("confirm-modal");
    var modalTitle = document.getElementById("modal-title");
    var modalMessage = document.getElementById("modal-message");
    var modalConfirm = document.getElementById("modal-confirm");
    var modalCancel = document.getElementById("modal-cancel");
    var pendingForm = null;

    function showConfirmModal(title, message, onConfirm) {
        if (!modal) {
            if (confirm(message)) {
                onConfirm();
            }
            return;
        }

        modalTitle.textContent = title || "Are you sure?";
        modalMessage.textContent = message || "This action cannot be undone.";
        modal.classList.add("active");

        function handleConfirm() {
            modal.classList.remove("active");
            cleanup();
            onConfirm();
        }

        function handleCancel() {
            modal.classList.remove("active");
            cleanup();
        }

        function handleOverlayClick(e) {
            if (e.target === modal) {
                handleCancel();
            }
        }

        function handleKeydown(e) {
            if (e.key === "Escape") {
                handleCancel();
            }
        }

        function cleanup() {
            modalConfirm.removeEventListener("click", handleConfirm);
            modalCancel.removeEventListener("click", handleCancel);
            modal.removeEventListener("click", handleOverlayClick);
            document.removeEventListener("keydown", handleKeydown);
        }

        modalConfirm.addEventListener("click", handleConfirm);
        modalCancel.addEventListener("click", handleCancel);
        modal.addEventListener("click", handleOverlayClick);
        document.addEventListener("keydown", handleKeydown);
    }


    /* ---------------------------------------------------------
       CLIENT-SIDE FORM VALIDATION HELPERS
       --------------------------------------------------------- */

    function markInvalid(field, message) {
        field.classList.add("is-invalid");
        field.classList.remove("is-valid");

        var group = field.closest(".form-group");
        if (!group) return;

        var existing = group.querySelector(".field-error");
        if (existing) existing.remove();

        if (message) {
            var err = document.createElement("div");
            err.className = "error field-error";
            err.textContent = message;
            group.appendChild(err);
        }
    }

    function markValid(field) {
        field.classList.remove("is-invalid");
        field.classList.add("is-valid");

        var group = field.closest(".form-group");
        if (group) {
            var existing = group.querySelector(".field-error");
            if (existing) existing.remove();
        }
    }

    function clearValidation(field) {
        field.classList.remove("is-invalid", "is-valid");
        var group = field.closest(".form-group");
        if (group) {
            var existing = group.querySelector(".field-error");
            if (existing) existing.remove();
        }
    }

    function isValidEmail(email) {
        var re = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
        return re.test(email);
    }

    function isValidPhone(phone) {
        var digits = phone.replace(/[\s\-\+\(\)]/g, "");
        return /^\d{7,15}$/.test(digits);
    }


    /* ---------------------------------------------------------
       PADDOCK FORM VALIDATION
       --------------------------------------------------------- */

    var paddockForm = document.getElementById("paddock-form");
    if (paddockForm) {
        paddockForm.addEventListener("submit", function (e) {
            var isValid = true;

            var paddockId = paddockForm.querySelector('[name="paddock_id"]');
            if (paddockId) {
                var val = paddockId.value.trim();
                if (!val) {
                    markInvalid(paddockId, "Paddock ID is required.");
                    isValid = false;
                } else if (parseInt(val) < 1) {
                    markInvalid(paddockId, "Paddock ID must be a positive number.");
                    isValid = false;
                } else {
                    markValid(paddockId);
                }
            }

            var paddockName = paddockForm.querySelector('[name="paddock_name"]');
            if (paddockName) {
                var val = paddockName.value.trim();
                if (!val) {
                    markInvalid(paddockName, "Paddock name is required.");
                    isValid = false;
                } else if (val.length < 2) {
                    markInvalid(paddockName, "Paddock name must be at least 2 characters.");
                    isValid = false;
                } else {
                    markValid(paddockName);
                }
            }

            var area = paddockForm.querySelector('[name="area_ha"]');
            if (area) {
                var val = parseFloat(area.value);
                if (isNaN(val) || val <= 0) {
                    markInvalid(area, "Area must be greater than zero.");
                    isValid = false;
                } else if (val > 100000) {
                    markInvalid(area, "Area seems unreasonably large.");
                    isValid = false;
                } else {
                    markValid(area);
                }
            }

            var contactName = paddockForm.querySelector('[name="contact_name"]');
            if (contactName) {
                var val = contactName.value.trim();
                if (!val) {
                    markInvalid(contactName, "Contact name is required.");
                    isValid = false;
                } else if (val.length < 2) {
                    markInvalid(contactName, "Contact name must be at least 2 characters.");
                    isValid = false;
                } else {
                    markValid(contactName);
                }
            }

            var contactEmail = paddockForm.querySelector('[name="contact_email"]');
            if (contactEmail) {
                var val = contactEmail.value.trim();
                if (!val) {
                    markInvalid(contactEmail, "Contact email is required.");
                    isValid = false;
                } else if (!isValidEmail(val)) {
                    markInvalid(contactEmail, "Enter a valid email address.");
                    isValid = false;
                } else {
                    markValid(contactEmail);
                }
            }

            var contactPhone = paddockForm.querySelector('[name="contact_phone"]');
            if (contactPhone) {
                var val = contactPhone.value.trim();
                if (val && !isValidPhone(val)) {
                    markInvalid(contactPhone, "Enter a valid phone number.");
                    isValid = false;
                } else {
                    markValid(contactPhone);
                }
            }

            if (!isValid) {
                e.preventDefault();
                showToast("Please fix the errors below.", "error");

                var firstInvalid = paddockForm.querySelector(".is-invalid");
                if (firstInvalid) {
                    firstInvalid.scrollIntoView({ behavior: "smooth", block: "center" });
                    firstInvalid.focus();
                }
            } else {
                e.preventDefault();
                showConfirmModal(
                    "Save Paddock",
                    "Are you sure you want to save this paddock?",
                    function () {
                        paddockForm.submit();
                    }
                );
            }
        });

        paddockForm.querySelectorAll(".form-control, .form-check-input").forEach(function (field) {
            field.addEventListener("blur", function () {
                var name = field.getAttribute("name");
                var val;

                if (field.type === "checkbox") {
                    return;
                }

                if (name === "paddock_id") {
                    val = field.value.trim();
                    if (!val) {
                        markInvalid(field, "Paddock ID is required.");
                    } else if (parseInt(val) < 1) {
                        markInvalid(field, "Must be a positive number.");
                    } else {
                        markValid(field);
                    }
                } else if (name === "paddock_name") {
                    val = field.value.trim();
                    if (!val) {
                        markInvalid(field, "Paddock name is required.");
                    } else if (val.length < 2) {
                        markInvalid(field, "Must be at least 2 characters.");
                    } else {
                        markValid(field);
                    }
                } else if (name === "area_ha") {
                    val = parseFloat(field.value);
                    if (isNaN(val) || val <= 0) {
                        markInvalid(field, "Area must be greater than zero.");
                    } else {
                        markValid(field);
                    }
                } else if (name === "contact_name") {
                    val = field.value.trim();
                    if (!val) {
                        markInvalid(field, "Contact name is required.");
                    } else if (val.length < 2) {
                        markInvalid(field, "Must be at least 2 characters.");
                    } else {
                        markValid(field);
                    }
                } else if (name === "contact_email") {
                    val = field.value.trim();
                    if (!val) {
                        markInvalid(field, "Email is required.");
                    } else if (!isValidEmail(val)) {
                        markInvalid(field, "Enter a valid email.");
                    } else {
                        markValid(field);
                    }
                } else if (name === "contact_phone") {
                    val = field.value.trim();
                    if (val && !isValidPhone(val)) {
                        markInvalid(field, "Enter a valid phone number.");
                    } else {
                        markValid(field);
                    }
                }
            });

            field.addEventListener("input", function () {
                clearValidation(field);
            });
        });
    }


    /* ---------------------------------------------------------
       MEASUREMENT FORM VALIDATION
       --------------------------------------------------------- */

    var measurementForm = document.getElementById("measurement-form");
    if (measurementForm) {
        measurementForm.addEventListener("submit", function (e) {
            var isValid = true;

            var paddock = measurementForm.querySelector('[name="paddock"]');
            if (paddock) {
                if (!paddock.value) {
                    markInvalid(paddock, "Please select a paddock.");
                    isValid = false;
                } else {
                    markValid(paddock);
                }
            }

            var date = measurementForm.querySelector('[name="measurement_date"]');
            if (date) {
                if (!date.value) {
                    markInvalid(date, "Measurement date is required.");
                    isValid = false;
                } else {
                    var selected = new Date(date.value);
                    var today = new Date();
                    today.setHours(23, 59, 59, 999);
                    if (selected > today) {
                        markInvalid(date, "Date cannot be in the future.");
                        isValid = false;
                    } else {
                        markValid(date);
                    }
                }
            }

            var cover = measurementForm.querySelector('[name="pasture_cover"]');
            if (cover) {
                var val = parseFloat(cover.value);
                if (isNaN(val)) {
                    markInvalid(cover, "Pasture cover is required.");
                    isValid = false;
                } else if (val < 500) {
                    markInvalid(cover, "Minimum value is 500 kg DM/ha.");
                    isValid = false;
                } else if (val > 5000) {
                    markInvalid(cover, "Maximum value is 5000 kg DM/ha.");
                    isValid = false;
                } else {
                    markValid(cover);
                }
            }

            var enteredBy = measurementForm.querySelector('[name="entered_by"]');
            if (enteredBy) {
                var val = enteredBy.value.trim();
                if (!val) {
                    markInvalid(enteredBy, "Please enter your name.");
                    isValid = false;
                } else if (val.length < 2) {
                    markInvalid(enteredBy, "Name must be at least 2 characters.");
                    isValid = false;
                } else {
                    markValid(enteredBy);
                }
            }

            if (!isValid) {
                e.preventDefault();
                showToast("Please fix the errors below.", "error");

                var firstInvalid = measurementForm.querySelector(".is-invalid");
                if (firstInvalid) {
                    firstInvalid.scrollIntoView({ behavior: "smooth", block: "center" });
                    firstInvalid.focus();
                }
            } else {
                e.preventDefault();
                showConfirmModal(
                    "Save Measurement",
                    "Are you sure you want to save this measurement?",
                    function () {
                        measurementForm.submit();
                    }
                );
            }
        });

        measurementForm.querySelectorAll(".form-control").forEach(function (field) {
            field.addEventListener("blur", function () {
                var name = field.getAttribute("name");
                var val;

                if (name === "paddock") {
                    if (!field.value) {
                        markInvalid(field, "Please select a paddock.");
                    } else {
                        markValid(field);
                    }
                } else if (name === "measurement_date") {
                    if (!field.value) {
                        markInvalid(field, "Date is required.");
                    } else {
                        var selected = new Date(field.value);
                        var today = new Date();
                        today.setHours(23, 59, 59, 999);
                        if (selected > today) {
                            markInvalid(field, "Date cannot be in the future.");
                        } else {
                            markValid(field);
                        }
                    }
                } else if (name === "pasture_cover") {
                    val = parseFloat(field.value);
                    if (isNaN(val)) {
                        markInvalid(field, "Pasture cover is required.");
                    } else if (val < 500) {
                        markInvalid(field, "Minimum is 500 kg DM/ha.");
                    } else if (val > 5000) {
                        markInvalid(field, "Maximum is 5000 kg DM/ha.");
                    } else {
                        markValid(field);
                    }
                } else if (name === "entered_by") {
                    val = field.value.trim();
                    if (!val) {
                        markInvalid(field, "Name is required.");
                    } else if (val.length < 2) {
                        markInvalid(field, "Must be at least 2 characters.");
                    } else {
                        markValid(field);
                    }
                }
            });

            field.addEventListener("input", function () {
                clearValidation(field);
            });
        });
    }


    /* ---------------------------------------------------------
       DASHBOARD NUMBER ANIMATION
       --------------------------------------------------------- */

    document.querySelectorAll(".dashboard-cards .number").forEach(function (el) {
        var target = parseInt(el.textContent.trim());
        if (isNaN(target)) return;

        var start = 0;
        var duration = 800;
        var startTime = null;

        function animate(timestamp) {
            if (!startTime) startTime = timestamp;
            var progress = Math.min((timestamp - startTime) / duration, 1);
            var eased = 1 - Math.pow(1 - progress, 3);
            el.textContent = Math.floor(eased * target);

            if (progress < 1) {
                requestAnimationFrame(animate);
            } else {
                el.textContent = target;
            }
        }

        el.textContent = "0";
        requestAnimationFrame(animate);
    });

});
