(function () {
    'use strict';

    const SELECTORS = {
        header: 'header.sticky-top',
        searchInput: 'form[role="search"] input[type="search"]',
        searchForm: 'form[role="search"]',
        backToTop: '#backToTopBtn',
        toastSelector: '.toast',
        productCard: '.product-card',
        counter: '[data-counter]',
        smoothAnchor: 'a[href^="#"]',
        loadingOverlay: '#loadingOverlay',
        cartBadge: '.badge-notification, .position-absolute.badge',
    };

    const classes = {
        searchActive: 'search-active',
        navShadow: 'shadow-lg',
        animatePulse: 'animate-pulse',
        showBackToTop: 'show-back-to-top',
    };

    function setUpNavbarShadow() {
        const header = document.querySelector(SELECTORS.header);
        if (!header) return;

        const onScroll = () => {
            if (window.scrollY > 40) {
                header.classList.add(classes.navShadow);
            } else {
                header.classList.remove(classes.navShadow);
            }
        };

        document.addEventListener('scroll', onScroll, { passive: true });
        onScroll();
    }

    function setUpSearchAnimation() {
        const searchForm = document.querySelector(SELECTORS.searchForm);
        const searchInput = document.querySelector(SELECTORS.searchInput);
        if (!searchForm || !searchInput) return;

        searchInput.addEventListener('focus', () => {
            searchForm.classList.add(classes.searchActive);
        });

        searchInput.addEventListener('blur', () => {
            searchForm.classList.remove(classes.searchActive);
        });

        searchForm.addEventListener('submit', () => {
            searchForm.classList.add('search-submitted');
            window.setTimeout(() => searchForm.classList.remove('search-submitted'), 600);
        });
    }

    function setUpBackToTopButton() {
        const button = document.querySelector(SELECTORS.backToTop);
        if (!button) return;

        const onScroll = () => {
            if (window.scrollY > 350) {
                button.style.opacity = '1';
                button.style.visibility = 'visible';
                button.style.transform = 'translateY(0)';
            } else {
                button.style.opacity = '0';
                button.style.visibility = 'hidden';
                button.style.transform = 'translateY(20px)';
            }
        };

        button.addEventListener('click', (event) => {
            event.preventDefault();
            window.scrollTo({ top: 0, behavior: 'smooth' });
        });

        document.addEventListener('scroll', onScroll, { passive: true });
        onScroll();
    }

    function setUpToasts() {
        if (typeof bootstrap === 'undefined') return;
        const toastElements = document.querySelectorAll(SELECTORS.toastSelector);
        toastElements.forEach((toastEl) => {
            const toast = new bootstrap.Toast(toastEl, { autohide: true, delay: 3200 });
            toast.show();
        });
    }

    function setUpSmoothScroll() {
        const anchors = document.querySelectorAll(SELECTORS.smoothAnchor);
        anchors.forEach((anchor) => {
            anchor.addEventListener('click', (event) => {
                const hash = anchor.getAttribute('href');
                if (!hash || hash === '#') return;
                const target = document.querySelector(hash);
                if (target) {
                    event.preventDefault();
                    target.scrollIntoView({ behavior: 'smooth', block: 'start' });
                }
            });
        });
    }

    function setUpProductHoverZoom() {
        const productCards = document.querySelectorAll(SELECTORS.productCard);
        productCards.forEach((card) => {
            const image = card.querySelector('img');
            if (!image) return;
            card.style.overflow = 'hidden';
            image.style.transition = 'transform 0.35s ease';
            card.addEventListener('mousemove', (event) => {
                const rect = card.getBoundingClientRect();
                const x = ((event.clientX - rect.left) / rect.width) * 30;
                const y = ((event.clientY - rect.top) / rect.height) * 30;
                image.style.transform = `translate(${x - 15}px, ${y - 15}px) scale(1.08)`;
            });
            card.addEventListener('mouseleave', () => {
                image.style.transform = 'translate(0, 0) scale(1)';
            });
        });
    }

    function initCounterAnimation() {
        const counters = document.querySelectorAll(SELECTORS.counter);
        if (!counters.length) return;

        const animate = (element) => {
            const target = parseInt(element.getAttribute('data-counter'), 10) || 0;
            const duration = parseInt(element.getAttribute('data-duration'), 10) || 1800;
            let start = 0;
            const startTime = performance.now();
            const step = (time) => {
                const progress = Math.min((time - startTime) / duration, 1);
                element.textContent = Math.floor(progress * target);
                if (progress < 1) {
                    requestAnimationFrame(step);
                } else {
                    element.textContent = target;
                }
            };
            requestAnimationFrame(step);
        };

        const observer = new IntersectionObserver((entries, obs) => {
            entries.forEach((entry) => {
                if (entry.isIntersecting) {
                    animate(entry.target);
                    obs.unobserve(entry.target);
                }
            });
        }, { threshold: 0.6 });

        counters.forEach((counter) => observer.observe(counter));
    }

    function setUpLoadingSpinner() {
        const overlay = document.querySelector(SELECTORS.loadingOverlay);
        if (!overlay) return;
        window.addEventListener('load', () => {
            overlay.style.opacity = '0';
            window.setTimeout(() => {
                overlay.style.display = 'none';
            }, 250);
        });
    }

    function animateCartBadgeUpdate() {
        const badges = document.querySelectorAll(SELECTORS.cartBadge);
        badges.forEach((badge) => {
            badge.classList.add('border', 'border-white');
            badge.animate(
                [
                    { transform: 'scale(1)' },
                    { transform: 'scale(1.15)' },
                    { transform: 'scale(1)' }
                ],
                { duration: 500, easing: 'ease-out' }
            );
            window.setTimeout(() => {
                badge.classList.remove('border', 'border-white');
            }, 550);
        });
    }

    function setUpColorTheme() {
        const searchForm = document.querySelector(SELECTORS.searchForm);
        if (!searchForm) return;
        searchForm.style.transition = 'box-shadow 0.3s ease, transform 0.3s ease';
        searchForm.addEventListener('focusin', () => {
            searchForm.style.boxShadow = '0 20px 50px rgba(37, 99, 235, 0.16)';
            searchForm.style.transform = 'translateY(-1px)';
        });
        searchForm.addEventListener('focusout', () => {
            searchForm.style.boxShadow = 'none';
            searchForm.style.transform = 'translateY(0)';
        });
    }

    function createBackToTopMarkup() {
        if (document.querySelector(SELECTORS.backToTop)) return;
        const button = document.createElement('button');
        button.id = 'backToTopBtn';
        button.type = 'button';
        button.innerHTML = '<i class="bi bi-arrow-up"></i>';
        button.setAttribute('aria-label', 'Back to top');
        button.style.position = 'fixed';
        button.style.right = '1.5rem';
        button.style.bottom = '1.5rem';
        button.style.width = '3.25rem';
        button.style.height = '3.25rem';
        button.style.borderRadius = '50%';
        button.style.border = 'none';
        button.style.background = 'var(--primary)';
        button.style.color = '#ffffff';
        button.style.boxShadow = '0 20px 40px rgba(15, 23, 42, 0.18)';
        button.style.display = 'none';
        button.style.alignItems = 'center';
        button.style.justifyContent = 'center';
        button.style.zIndex = '1100';
        button.style.transition = 'all 0.35s ease';
        document.body.appendChild(button);
    }

    function createToastContainer() {
        if (document.querySelector('#toastContainer')) return;
        const wrapper = document.createElement('div');
        wrapper.id = 'toastContainer';
        wrapper.className = 'position-fixed bottom-0 end-0 p-3';
        wrapper.style.zIndex = '1111';
        document.body.appendChild(wrapper);
    }

    function createLoadingOverlay() {
        if (document.querySelector(SELECTORS.loadingOverlay)) return;
        const overlay = document.createElement('div');
        overlay.id = 'loadingOverlay';
        overlay.style.position = 'fixed';
        overlay.style.inset = '0';
        overlay.style.background = 'rgba(255, 255, 255, 0.92)';
        overlay.style.display = 'flex';
        overlay.style.alignItems = 'center';
        overlay.style.justifyContent = 'center';
        overlay.style.zIndex = '1200';
        overlay.style.transition = 'opacity 0.3s ease';
        overlay.innerHTML = '<div class="spinner-border text-primary" role="status" aria-label="Loading"><span class="visually-hidden">Loading...</span></div>';
        document.body.appendChild(overlay);
    }

    function init() {
        createBackToTopMarkup();
        createToastContainer();
        createLoadingOverlay();
        setUpNavbarShadow();
        setUpSearchAnimation();
        setUpBackToTopButton();
        setUpToasts();
        setUpSmoothScroll();
        setUpProductHoverZoom();
        initCounterAnimation();
        setUpLoadingSpinner();
        setUpColorTheme();
        window.animateCartBadgeUpdate = animateCartBadgeUpdate;
    }

    document.addEventListener('DOMContentLoaded', init);
})();
