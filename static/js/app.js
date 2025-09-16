class TuitionPaymentApp {
    constructor() {
        this.currentUser = null;
        this.currentTransaction = null;
        this.init();
    }

    init() {
        this.setupEventListeners();
        this.showSection('loginSection');
    }

    setupEventListeners() {
        document.getElementById('loginForm')?.addEventListener('submit', (e) => {
            e.preventDefault();
            this.login();
        });

        document.getElementById('paymentForm')?.addEventListener('submit', (e) => {
            e.preventDefault();
            this.initPayment();
        });

        document.getElementById('studentId')?.addEventListener('input', (e) => {
            this.handleStudentSearch(e.target.value);
        });

        document.getElementById('terms')?.addEventListener('change', () => {
            this.checkPaymentConditions();
        });
    }

    async login() {
        const username = document.getElementById('username').value;
        const password = document.getElementById('password').value;
        
        try {
            const response = await fetch('/auth/login', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ username, password })
            });
            
            if (response.ok) {
                this.currentUser = await response.json();
                this.showPaymentForm();
            } else {
                const error = await response.json();
                this.showAlert('Đăng nhập thất bại: ' + error.detail, 'danger');
            }
        } catch (error) {
            this.showAlert('Lỗi kết nối: ' + error.message, 'danger');
        }
    }

    showPaymentForm() {
        this.showSection('paymentSection');
        
        document.getElementById('userFullName').textContent = this.currentUser.full_name;
        document.getElementById('userEmail').textContent = this.currentUser.email;
        document.getElementById('userPhone').textContent = this.currentUser.phone_number;
        document.getElementById('userBalance').textContent = this.formatCurrency(this.currentUser.available_balance);
        
        document.getElementById('paymentNav').style.display = 'block';
        document.getElementById('studentsNav').style.display = 'block';
        document.getElementById('transactionsNav').style.display = 'block';
        
        this.updateActiveNav('paymentSection');
    }

    async handleStudentSearch(studentId) {
        if (studentId.length < 3) {
            this.clearStudentInfo();
            return;
        }
        
        try {
            const response = await fetch(`/api/students/${studentId}`);
            if (response.ok) {
                const student = await response.json();
                this.fillStudentInfo(student);
            } else {
                this.clearStudentInfo();
            }
        } catch (error) {
            this.clearStudentInfo();
        }
    }

    fillStudentInfo(student) {
        document.getElementById('studentName').value = student.full_name;
        document.getElementById('tuitionAmount').value = student.tuition_amount;
        this.checkPaymentConditions();
    }

    clearStudentInfo() {
        document.getElementById('studentName').value = '';
        document.getElementById('tuitionAmount').value = '';
        this.checkPaymentConditions();
    }

    checkPaymentConditions() {
        const studentId = document.getElementById('studentId').value;
        const terms = document.getElementById('terms').checked;
        const tuitionAmount = parseFloat(document.getElementById('tuitionAmount').value) || 0;
        const balance = this.currentUser?.available_balance || 0;
        
        const canPay = studentId && terms && tuitionAmount > 0 && tuitionAmount <= balance;
        document.getElementById('confirmBtn').disabled = !canPay;
    }

    async initPayment() {
        const studentId = document.getElementById('studentId').value;
        const amount = parseFloat(document.getElementById('tuitionAmount').value);
        
        try {
            const response = await fetch('/payments/init', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    payer_username: this.currentUser.username,
                    student_id: studentId,
                    amount: amount
                })
            });
            
            if (response.ok) {
                this.currentTransaction = await response.json();
                await this.sendOTP();
            } else {
                const error = await response.json();
                this.showAlert('Lỗi khởi tạo giao dịch: ' + error.detail, 'danger');
            }
        } catch (error) {
            this.showAlert('Lỗi: ' + error.message, 'danger');
        }
    }

    async sendOTP() {
        try {
            const response = await fetch('/payments/send-otp', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ transaction_id: this.currentTransaction.id })
            });
            
            if (response.ok) {
                await response.json();
                this.showSection('otpSection');
                this.showAlert('Mã OTP đã được gửi tới email của bạn. Vui lòng kiểm tra hộp thư.', 'info');
            } else {
                const error = await response.json();
                this.showAlert('Lỗi gửi OTP: ' + (error.detail || 'Unknown error'), 'danger');
            }
        } catch (error) {
            this.showAlert('Lỗi gửi OTP: ' + error.message, 'danger');
        }
    }

    async verifyOTP() {
        const otpCode = document.getElementById('otpCode').value;
        
        if (!otpCode || otpCode.length !== 6) {
            this.showAlert('Vui lòng nhập đúng mã OTP 6 số.', 'warning');
            return;
        }
        
        try {
            const response = await fetch('/payments/verify-otp', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    transaction_id: this.currentTransaction.id,
                    otp_code: otpCode
                })
            });
            
            if (response.ok) {
                await this.confirmPayment();
            } else {
                this.showAlert('OTP không hợp lệ hoặc đã hết hạn', 'danger');
            }
        } catch (error) {
            this.showAlert('Lỗi: ' + error.message, 'danger');
        }
    }

    async confirmPayment() {
        try {
            const response = await fetch('/payments/confirm', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ transaction_id: this.currentTransaction.id })
            });
            
            if (response.ok) {
                const result = await response.json();
                this.showResult('success', `Giao dịch thành công! Số dư mới: ${this.formatCurrency(result.new_balance)}`);
                this.currentUser.available_balance = result.new_balance;
                this.updateUserBalance();
            } else {
                const error = await response.json();
                this.showResult('error', 'Giao dịch thất bại: ' + error.detail);
            }
        } catch (error) {
            this.showResult('error', 'Lỗi: ' + error.message);
        }
    }

    showResult(type, message) {
        this.showSection('resultSection');
        
        const resultIcon = document.getElementById('resultIcon');
        const resultTitle = document.getElementById('resultTitle');
        const resultMessage = document.getElementById('resultMessage');
        
        if (type === 'success') {
            resultIcon.innerHTML = '<i class="fas fa-check-circle fa-5x text-success mb-3"></i>';
            resultTitle.textContent = 'Giao dịch thành công!';
            resultTitle.className = 'text-success';
        } else {
            resultIcon.innerHTML = '<i class="fas fa-times-circle fa-5x text-danger mb-3"></i>';
            resultTitle.textContent = 'Giao dịch thất bại';
            resultTitle.className = 'text-danger';
        }
        
        resultMessage.textContent = message;
    }

    updateUserBalance() {
        document.getElementById('userBalance').textContent = this.formatCurrency(this.currentUser.available_balance);
    }

    showSection(sectionId) {
        document.querySelectorAll('.section').forEach(section => {
            section.classList.remove('active');
        });
        document.getElementById(sectionId)?.classList.add('active');
    }

    updateActiveNav(sectionId) {
        document.querySelectorAll('.nav-link').forEach(link => link.classList.remove('active'));
        const activeLink = document.querySelector(`[onclick="showSection('${sectionId}')"]`);
        if (activeLink) activeLink.classList.add('active');
    }

    showAlert(message, type = 'info') {
        const alertDiv = document.createElement('div');
        alertDiv.className = `alert alert-${type} alert-dismissible fade show`;
        alertDiv.innerHTML = `
            ${message}
            <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
        `;
        
        const container = document.querySelector('.main-container');
        container.insertBefore(alertDiv, container.firstChild);
        
        setTimeout(() => {
            if (alertDiv.parentNode) {
                alertDiv.remove();
            }
        }, 5000);
    }

    formatCurrency(amount) {
        return new Intl.NumberFormat('vi-VN', {
            style: 'currency',
            currency: 'VND'
        }).format(amount);
    }

    resetForm() {
        this.showSection('paymentSection');
        document.getElementById('studentId').value = '';
        document.getElementById('studentName').value = '';
        document.getElementById('tuitionAmount').value = '';
        document.getElementById('terms').checked = false;
        document.getElementById('otpCode').value = '';
        this.currentTransaction = null;
        this.checkPaymentConditions();
    }
}

// Global functions
function showSection(sectionId) {
    app.showSection(sectionId);
    app.updateActiveNav(sectionId);
}

function verifyOTP() {
    app.verifyOTP();
}

function resetForm() {
    app.resetForm();
}

// Initialize app
document.addEventListener('DOMContentLoaded', () => {
    window.app = new TuitionPaymentApp();
});