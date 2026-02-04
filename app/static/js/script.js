// ========= DOM READY =========
document.addEventListener('DOMContentLoaded', () => {
    const mobileMenuBtn = document.getElementById('mobile-menu-btn');
    const mobileMenu = document.getElementById('mobile-menu');
    const menuIcon = document.getElementById('menu-icon');
    const closeIcon = document.getElementById('close-icon');
    let isMenuOpen = false;

    // ========= Mobile Menu Toggle =========
    const toggleMenu = () => {
        isMenuOpen = !isMenuOpen;
        mobileMenu.classList.toggle('hidden', !isMenuOpen);
        menuIcon.classList.toggle('hidden', isMenuOpen);
        closeIcon.classList.toggle('hidden', !isMenuOpen);
    };

    if (mobileMenuBtn) {
        mobileMenuBtn.addEventListener('click', toggleMenu);
    }

    // Close menu on link click
    mobileMenu?.querySelectorAll('a').forEach(link => {
        link.addEventListener('click', () => {
            if (isMenuOpen) toggleMenu();
        });
    });

    // ========= Smooth Scrolling =========
    document.querySelectorAll('a[href^="#"]').forEach(link => {
        link.addEventListener('click', e => {
            e.preventDefault();
            const targetId = link.getAttribute('href');
            const targetEl = document.querySelector(targetId);
            if (targetEl) {
                window.scrollTo({
                    top: targetEl.offsetTop - 80,
                    behavior: 'smooth'
                });
            }
        });
    });

    // ========= Fade-in on Scroll =========
    const fadeEls = document.querySelectorAll('.fade-in-on-scroll');
    const fadeObserver = new IntersectionObserver(entries => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.style.opacity = '1';
                entry.target.style.transform = 'translateY(0)';
                fadeObserver.unobserve(entry.target);
            }
        });
    }, { threshold: 0.1, rootMargin: '0px 0px -50px 0px' });

    fadeEls.forEach(el => {
        el.style.opacity = '0';
        el.style.transform = 'translateY(30px)';
        fadeObserver.observe(el);
    });

    // ========= Counter Animation =========
    const animateCounter = (el, target) => {
        const duration = 2000;
        const start = performance.now();

        const update = now => {
            const progress = Math.min((now - start) / duration, 1);
            let value = 0;

            if (target.includes('K')) {
                const num = parseInt(target) * 1000;
                value = Math.floor(progress * num);
                el.textContent = value >= 1000 ? Math.floor(value / 1000) + 'K+' : value + '+';
            } else if (target.includes('%')) {
                const num = parseInt(target);
                value = Math.floor(progress * num);
                el.textContent = value + '%';
            } else if (target.includes('/')) {
                el.textContent = progress >= 0.5 ? target : '0/0';
            } else {
                const num = parseInt(target);
                value = Math.floor(progress * num);
                el.textContent = value + '+';
            }

            if (progress < 1) requestAnimationFrame(update);
        };

        requestAnimationFrame(update);
    };

    const statsSection = document.querySelector('.grid.grid-cols-2.md\\:grid-cols-4');
    if (statsSection) {
        const statsObserver = new IntersectionObserver(entries => {
            entries.forEach(entry => {
                if (entry.isIntersecting) {
                    entry.target.querySelectorAll('.text-3xl.md\\:text-4xl')
                        .forEach(stat => animateCounter(stat, stat.textContent));
                    statsObserver.unobserve(entry.target);
                }
            });
        }, { threshold: 0.5 });
        statsObserver.observe(statsSection);
    }

    // ========= Parallax Effect =========
    window.addEventListener('scroll', () => {
        const scrolled = window.scrollY;
        document.querySelectorAll('.blur-circle-1, .blur-circle-2').forEach((circle, i) => {
            const speed = 0.3 + (i * 0.1);
            circle.style.transform = `translateY(${-scrolled * speed}px)`;
        });
    });

    // ========= Hover Effects =========
    document.querySelectorAll('.service-card').forEach(card => {
        card.addEventListener('mouseenter', () => {
            card.style.transform = 'translateY(-10px)';
            card.style.boxShadow = '0 25px 50px -12px rgba(16, 185, 129, 0.1)';
        });
        card.addEventListener('mouseleave', () => {
            card.style.transform = 'translateY(0)';
            card.style.boxShadow = 'none';
        });
    });

    // ========= Ripple Effect on Buttons =========
    document.querySelectorAll('button').forEach(btn => {
        btn.addEventListener('click', e => {
            const rect = btn.getBoundingClientRect();
            const ripple = document.createElement('span');
            const size = Math.max(rect.width, rect.height);
            ripple.style.width = ripple.style.height = `${size}px`;
            ripple.style.left = `${e.clientX - rect.left - size / 2}px`;
            ripple.style.top = `${e.clientY - rect.top - size / 2}px`;
            ripple.className = 'ripple';
            btn.appendChild(ripple);
            setTimeout(() => ripple.remove(), 600);
        });
    });

    // ========= Floating Cards Delay =========
    document.querySelectorAll('.animate-float').forEach((card, i) => {
        card.style.animationDelay = `${i * 0.2}s`;
    });
});

// ========= Ripple & Fade CSS =========
const style = document.createElement('style');
style.textContent = `
    button {
        position: relative;
        overflow: hidden;
    }
    .ripple {
        position: absolute;
        border-radius: 50%;
        background: rgba(255, 255, 255, 0.3);
        transform: scale(0);
        animation: ripple-animation 0.6s linear;
        pointer-events: none;
    }
    @keyframes ripple-animation {
        to {
            transform: scale(2);
            opacity: 0;
        }
    }
    .fade-in-on-scroll {
        transition: opacity 0.8s ease, transform 0.8s ease;
    }
`;
document.head.appendChild(style);


    // Mobile Menu Toggle
    const mobileMenuBtn = document.getElementById("mobile-menu-btn");
    const mobileMenu = document.getElementById("mobile-menu");
    const menuIcon = document.getElementById("menu-icon");
    const closeIcon = document.getElementById("close-icon");

    mobileMenuBtn.addEventListener("click", () => {
        mobileMenu.classList.toggle("hidden");
        menuIcon.classList.toggle("hidden");
        closeIcon.classList.toggle("hidden");
    });

    // Desktop Sliding Menu
    const desktopMenuBtn = document.getElementById("desktop-menu-btn");
    const sideMenu = document.getElementById("side-menu");
    const sideMenuClose = document.getElementById("side-menu-close");

    desktopMenuBtn.addEventListener("click", () => {
        sideMenu.classList.remove("translate-x-full");
    });

    sideMenuClose.addEventListener("click", () => {
        sideMenu.classList.add("translate-x-full");
    });

