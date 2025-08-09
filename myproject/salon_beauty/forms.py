# salon_beauty/forms.py

from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth.models import User
from .models import StoreProfile, Customer, Service, Sale, SaleItem

# ----------------------------------------------------
# Form สำหรับหน้า Login (CustomAuthenticationForm)
# ----------------------------------------------------
class CustomAuthenticationForm(AuthenticationForm):
    username = forms.CharField(
        widget=forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'ชื่อผู้ใช้'}),
        help_text=''
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={'class': 'form-input', 'placeholder': 'รหัสผ่าน'}),
        help_text=''
    )

# ----------------------------------------------------
# Form สำหรับหน้าสมัครสมาชิก (StoreRegistrationForm)
# ----------------------------------------------------
class StoreRegistrationForm(UserCreationForm):
    username = forms.CharField(
        widget=forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'ชื่อผู้ใช้'}),
        help_text=''
    )
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={'class': 'form-input', 'placeholder': 'อีเมล'}),
        help_text=''
    )
    store_name = forms.CharField(
        max_length=255,
        widget=forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'ชื่อร้านค้า'}),
        label="ชื่อร้านค้า"
    )
    store_address = forms.CharField(
        widget=forms.Textarea(attrs={'class': 'form-input', 'placeholder': 'ที่อยู่ร้านค้า', 'rows': 3}),
        label="ที่อยู่ร้านค้า"
    )
    store_phone = forms.CharField(
        max_length=20,
        widget=forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'เบอร์โทรศัพท์ร้านค้า'}),
        label="เบอร์โทรศัพท์ร้านค้า"
    )
    store_email = forms.EmailField(
        widget=forms.EmailInput(attrs={'class': 'form-input', 'placeholder': 'อีเมลร้านค้า'}),
        label="อีเมลร้านค้า"
    )

    class Meta(UserCreationForm.Meta):
        model = User
        fields = UserCreationForm.Meta.fields + ('email', 'store_name', 'store_address', 'store_phone', 'store_email')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if 'password' in self.fields:
            self.fields['password'].help_text = ''
            self.fields['password'].label = "รหัสผ่าน"
        if 'password2' in self.fields:
            self.fields['password2'].help_text = ''
            self.fields['password2'].label = "ยืนยันรหัสผ่าน"

    def save(self, commit=True):
        user = super().save(commit=False)
        if commit:
            user.save()
            StoreProfile.objects.create(
                user=user,
                store_name=self.cleaned_data['store_name'],
                store_address=self.cleaned_data['store_address'],
                store_phone=self.cleaned_data['store_phone'],
                store_email=self.cleaned_data['store_email'],
            )
        return user

# ----------------------------------------------------
# Form ใหม่สำหรับลูกค้าใช้กรอกข้อมูล
# ----------------------------------------------------
class CustomerRegistrationForm(forms.ModelForm):
    class Meta:
        model = Customer
        fields = ['customer_name', 'customer_phone', 'customer_email']
        labels = {
            'customer_name': 'ชื่อ-นามสกุล',
            'customer_phone': 'เบอร์โทรศัพท์',
            'customer_email': 'อีเมล (ถ้ามี)',
        }
        widgets = {
            'customer_name': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'ชื่อ-นามสกุล'}),
            'customer_phone': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'เบอร์โทรศัพท์'}),
            'customer_email': forms.EmailInput(attrs={'class': 'form-input', 'placeholder': 'อีเมล'}),
        }

# ----------------------------------------------------
# Form สำหรับการจัดการบริการของร้านค้า
# ----------------------------------------------------
class ServiceForm(forms.ModelForm):
    class Meta:
        model = Service
        fields = ['service_name', 'description', 'price', 'promotion']
        labels = {
            'service_name': 'ชื่อบริการ',
            'description': 'รายละเอียด',
            'price': 'ราคา',
            'promotion': 'โปรโมชั่น',
        }
        widgets = {
            'service_name': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'ชื่อบริการ'}),
            'description': forms.Textarea(attrs={'class': 'form-input', 'placeholder': 'รายละเอียดบริการ', 'rows': 3}),
            'price': forms.NumberInput(attrs={'class': 'form-input', 'placeholder': 'ราคา'}),
            'promotion': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'โปรโมชั่น'}),
        }
        
# ----------------------------------------------------
# Form สำหรับการจัดการการขาย
# ----------------------------------------------------
class SaleForm(forms.ModelForm):
    class Meta:
        model = Sale
        fields = ['customer', 'total_price']
        labels = {
            'customer': 'ลูกค้า',
            'total_price': 'ราคารวม',
        }
        
# ----------------------------------------------------
# Form สำหรับการจัดการรายการในรายการขาย
# ----------------------------------------------------
class SaleItemForm(forms.ModelForm):
    class Meta:
        model = SaleItem
        fields = ['service', 'quantity', 'price_at_sale']
        labels = {
            'service': 'บริการ',
            'quantity': 'จำนวน',
            'price_at_sale': 'ราคา ณ เวลาขาย',
        }
