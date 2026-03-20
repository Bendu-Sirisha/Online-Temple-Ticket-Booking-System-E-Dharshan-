// ===== MOBILE MENU TOGGLE =====
const hamburger = document.getElementById('hamburger');
const navMenu = document.getElementById('navMenu');

hamburger.addEventListener('click', () => {
    hamburger.classList.toggle('active');
    navMenu.classList.toggle('active');
});

// Close menu when clicking on nav links
const navLinks = document.querySelectorAll('.nav-link');
navLinks.forEach(link => {
    link.addEventListener('click', (e) => {
        // Only close if it's not a dropdown toggle
        if (!link.classList.contains('user-toggle') && !link.classList.contains('admin-toggle')) {
            hamburger.classList.remove('active');
            navMenu.classList.remove('active');
        }
    });
});

// ===== DROPDOWN MENUS =====
const userToggle = document.getElementById('userToggle');
const userDropdown = document.getElementById('userDropdown');
const adminToggle = document.getElementById('adminToggle');
const adminDropdown = document.getElementById('adminDropdown');

if (userToggle) {
    userToggle.addEventListener('click', (e) => {
        e.preventDefault();
        userDropdown.classList.toggle('active');
        if (adminDropdown) adminDropdown.classList.remove('active');
    });
}

if (adminToggle) {
    adminToggle.addEventListener('click', (e) => {
        e.preventDefault();
        adminDropdown.classList.toggle('active');
        if (userDropdown) userDropdown.classList.remove('active');
    });
}

// Close dropdowns when clicking outside
document.addEventListener('click', (e) => {
    if (userToggle && !userToggle.parentElement.contains(e.target)) {
        if (userDropdown) userDropdown.classList.remove('active');
    }
    if (adminToggle && !adminToggle.parentElement.contains(e.target)) {
        if (adminDropdown) adminDropdown.classList.remove('active');
    }
});

// ===== SMOOTH SCROLL =====
function scrollToSection(e, sectionId) {
    e.preventDefault();
    const section = document.getElementById(sectionId);
    if (section) {
        section.scrollIntoView({ behavior: 'smooth' });
        hamburger.classList.remove('active');
        navMenu.classList.remove('active');
    }
}

// ===== SCROLL TO TOP =====
const scrollTopBtn = document.getElementById('scrollTopBtn');

window.addEventListener('scroll', () => {
    if (window.pageYOffset > 300) {
        scrollTopBtn.classList.add('show');
    } else {
        scrollTopBtn.classList.remove('show');
    }
});

function scrollToTop() {
    window.scrollTo({
        top: 0,
        behavior: 'smooth'
    });
}

// ===== FORM SUBMISSION =====
const contactForm = document.getElementById('contactForm');
if (contactForm) {
    contactForm.addEventListener('submit', (e) => {
        e.preventDefault();
        
        // Get form data
        const formData = new FormData(contactForm);
        const name = formData.get('name') || e.target[0].value;
        const email = formData.get('email') || e.target[1].value;
        const message = formData.get('message') || e.target[2].value;
        
        // Basic validation
        if (!name || !email || !message) {
            showAlert('Please fill in all fields', 'error');
            return;
        }
        
        // Email validation
        const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
        if (!emailRegex.test(email)) {
            showAlert('Please enter a valid email address', 'error');
            return;
        }
        
        // Simulate form submission
        showAlert('Thank you for your message. We will get back to you soon!', 'success');
        contactForm.reset();
    });
}

// ===== ALERT NOTIFICATION =====
function showAlert(message, type = 'info') {
    const alertDiv = document.createElement('div');
    alertDiv.className = `alert alert-${type} alert-dismissible`;
    alertDiv.setAttribute('role', 'alert');
    alertDiv.innerHTML = `
        <button type="button" class="close-btn" onclick="this.parentElement.style.display='none';">&times;</button>
        <i class="fas fa-info-circle"></i> ${message}
    `;
    
    const container = document.querySelector('.messages-container') || 
                     document.body.insertBefore(document.createElement('div'), document.body.firstChild);
    
    if (!container.classList.contains('messages-container')) {
        container.className = 'messages-container';
    }
    
    container.appendChild(alertDiv);
    
    // Auto remove after 5 seconds
    setTimeout(() => {
        alertDiv.style.opacity = '0';
        setTimeout(() => alertDiv.remove(), 300);
    }, 5000);
}

// ===== ANIMATIONS ON SCROLL =====
function revealOnScroll() {
    const reveals = document.querySelectorAll('.feature-card, .step, .contact-item');
    
    reveals.forEach(reveal => {
        const windowHeight = window.innerHeight;
        const elementTop = reveal.getBoundingClientRect().top;
        const elementVisible = 150;
        
        if (elementTop < windowHeight - elementVisible) {
            reveal.style.animation = 'fadeInUp 0.6s ease forwards';
        }
    });
}

window.addEventListener('scroll', revealOnScroll);

// ===== ACTIVE NAV LINK ON SCROLL =====
function setActiveNavLink() {
    const sections = document.querySelectorAll('section[id]');
    const scrollPosition = window.scrollY + 100;
    
    sections.forEach(section => {
        const sectionTop = section.offsetTop;
        const sectionHeight = section.offsetHeight;
        
        if (scrollPosition >= sectionTop && scrollPosition < sectionTop + sectionHeight) {
            const navLinks = document.querySelectorAll('.nav-link');
            navLinks.forEach(link => link.style.color = 'white');
            
            const activeLink = document.querySelector(`.nav-link[href="#${section.id}"]`);
            if (activeLink) {
                activeLink.style.color = 'var(--secondary-color)';
            }
        }
    });
}

window.addEventListener('scroll', setActiveNavLink);

// ===== PAGE LOAD ANIMATION =====
document.addEventListener('DOMContentLoaded', () => {
    // Add fade-in animation to page
    document.body.style.opacity = '1';
    
    // Initialize tooltips or other features if needed
    console.log('E-Dharshan website loaded successfully');
});

// ===== KEYBOARD NAVIGATION =====
document.addEventListener('keydown', (e) => {
    // Close dropdowns on Escape key
    if (e.key === 'Escape') {
        if (userDropdown) userDropdown.classList.remove('active');
        if (adminDropdown) adminDropdown.classList.remove('active');
        hamburger.classList.remove('active');
        navMenu.classList.remove('active');
    }
    
    // Scroll to top on Home key
    if (e.key === 'Home') {
        e.preventDefault();
        scrollToTop();
    }
});

// ===== UTILITY FUNCTIONS =====

// Debounce function for performance
function debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}

// Check if element is in viewport
function isElementInViewport(el) {
    const rect = el.getBoundingClientRect();
    return (
        rect.top >= 0 &&
        rect.left >= 0 &&
        rect.bottom <= (window.innerHeight || document.documentElement.clientHeight) &&
        rect.right <= (window.innerWidth || document.documentElement.clientWidth)
    );
}

// Add animation keyframes
const style = document.createElement('style');
style.textContent = `
    @keyframes fadeInUp {
        from {
            opacity: 0;
            transform: translateY(30px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }
`;
document.head.appendChild(style);

// ===== ACCESSIBILITY IMPROVEMENTS =====

// Add focus styles for keyboard navigation
const interactiveElements = document.querySelectorAll('a, button, input, textarea, select');
interactiveElements.forEach(element => {
    element.addEventListener('focus', function() {
        this.style.outline = '2px solid var(--primary-color)';
        this.style.outlineOffset = '2px';
    });
    
    element.addEventListener('blur', function() {
        this.style.outline = 'none';
    });
});