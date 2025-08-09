# salon_beauty/views.py

import qrcode
from io import BytesIO
import base64
from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from .forms import CustomAuthenticationForm, StoreRegistrationForm, CustomerRegistrationForm, ServiceForm
from .models import UserProfile, StoreProfile, Customer, Service, Sale, SaleItem

def home_view(request):
    """
    View สำหรับหน้าแรกของเว็บไซต์
    """
    return render(request, 'salon_beauty/home.html')

def login_view(request):
    """
    View สำหรับการเข้าสู่ระบบ
    """
    if request.method == 'POST':
        form = CustomAuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None:
                login(request, user)
                return redirect('user_dashboard')
            else:
                form.add_error(None, "ชื่อผู้ใช้หรือรหัสผ่านไม่ถูกต้อง")
    else:
        form = CustomAuthenticationForm()
    return render(request, 'salon_beauty/login.html', {'form': form})

def logout_view(request):
    """
    View สำหรับการออกจากระบบ
    """
    logout(request)
    return redirect('login')

@login_required
def user_dashboard_view(request):
    """
    View สำหรับหน้าแดชบอร์ดของผู้ใช้
    จะแสดงข้อมูลร้านค้า, QR Code, ข้อมูลลูกค้า, บริการ, และการขาย
    """
    user = request.user
    store_profile = None
    is_store = False
    is_approved = False
    qr_code_image = None
    customer_form_url = None
    customers = None
    services = None
    sales = None

    try:
        store_profile = user.store_profile
        is_store = True
        if store_profile.status == 'approved':
            is_approved = True
            
            # สร้าง URL และ QR Code สำหรับฟอร์มลูกค้า
            customer_form_url = request.build_absolute_uri(
                reverse('customer_registration', args=[store_profile.id])
            )
            qr = qrcode.QRCode(version=1, error_correction=qrcode.constants.ERROR_CORRECT_L, box_size=10, border=4)
            qr.add_data(customer_form_url)
            qr.make(fit=True)
            img = qr.make_image(fill_color="black", back_color="white")
            buffer = BytesIO()
            img.save(buffer, format="PNG")
            qr_code_image = base64.b64encode(buffer.getvalue()).decode()
            
            # ดึงข้อมูลลูกค้า, บริการ, และการขายของร้านค้านี้
            customers = Customer.objects.filter(store=store_profile)
            services = Service.objects.filter(store=store_profile)
            sales = Sale.objects.filter(store=store_profile)

    except StoreProfile.DoesNotExist:
        pass

    context = {
        'user': user,
        'is_store': is_store,
        'store_profile': store_profile,
        'last_login': user.last_login,
        'is_approved': is_approved,
        'qr_code_image': qr_code_image,
        'customer_form_url': customer_form_url,
        'customers': customers,
        'services': services,
        'sales': sales,
    }
    return render(request, 'salon_beauty/user_dashboard.html', context)

@login_required
def add_service(request):
    """
    View สำหรับการเพิ่มบริการใหม่ของร้านค้า
    """
    store_profile = get_object_or_404(StoreProfile, user=request.user)
    if request.method == 'POST':
        form = ServiceForm(request.POST)
        if form.is_valid():
            service = form.save(commit=False)
            service.store = store_profile
            service.save()
            return redirect('user_dashboard')
    else:
        form = ServiceForm()
    return render(request, 'salon_beauty/add_service.html', {'form': form})

@login_required
def create_sale(request, customer_id):
    """
    View สำหรับการสร้างรายการขายใหม่
    """
    store_profile = get_object_or_404(StoreProfile, user=request.user)
    customer = get_object_or_404(Customer, id=customer_id, store=store_profile)
    services = Service.objects.filter(store=store_profile)

    if request.method == 'POST':
        selected_service_id = request.POST.get('service')
        if selected_service_id:
            service = get_object_or_404(Service, id=selected_service_id)
            sale = Sale.objects.create(store=store_profile, customer=customer, total_price=service.price)
            SaleItem.objects.create(sale=sale, service=service, quantity=1, price_at_sale=service.price)
            return redirect('user_dashboard')
    
    context = {
        'customer': customer,
        'services': services,
    }
    return render(request, 'salon_beauty/create_sale.html', context)

@login_required
def customer_history_view(request, customer_id):
    """
    View เพื่อแสดงประวัติการให้บริการของลูกค้า
    """
    store_profile = get_object_or_404(StoreProfile, user=request.user)
    customer = get_object_or_404(Customer, id=customer_id, store=store_profile)
    sales = Sale.objects.filter(customer=customer).order_by('-created_at')

    context = {
        'customer': customer,
        'sales': sales,
    }
    return render(request, 'salon_beauty/customer_history.html', context)

def store_signup_view(request):
    """
    View สำหรับการลงทะเบียนร้านค้า
    """
    if request.method == 'POST':
        form = StoreRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('user_dashboard')
    else:
        form = StoreRegistrationForm()
    return render(request, 'salon_beauty/store_signup.html', {'form': form})

def customer_registration_view(request, store_id):
    """
    View สำหรับการลงทะเบียนลูกค้าผ่าน QR Code
    """
    store = get_object_or_404(StoreProfile, id=store_id)
    if request.method == 'POST':
        form = CustomerRegistrationForm(request.POST)
        if form.is_valid():
            customer = form.save(commit=False)
            customer.store = store
            customer.save()
            return render(request, 'salon_beauty/customer_thankyou.html', {'store_name': store.store_name})
    else:
        form = CustomerRegistrationForm()
    return render(request, 'salon_beauty/customer_form.html', {'form': form, 'store': store})
