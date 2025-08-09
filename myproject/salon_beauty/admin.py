# salon_beauty/admin.py

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.models import User
from .models import UserProfile, StoreProfile, Customer, Service, Sale, SaleItem

# Inline classes for better admin experience
# คลาส Inline สำหรับการจัดการข้อมูลในหน้าเดียวกัน
class UserProfileInline(admin.StackedInline):
    model = UserProfile
    can_delete = False
    verbose_name_plural = 'UserProfile'

class ServiceInline(admin.TabularInline):
    model = Service
    extra = 1
    fields = ('service_name', 'price', 'promotion', 'description')

class CustomerInline(admin.TabularInline):
    model = Customer
    extra = 1
    fields = ('customer_name', 'customer_phone', 'customer_email')
    readonly_fields = ('visit_date',)

class SaleItemInline(admin.TabularInline):
    model = SaleItem
    extra = 1
    raw_id_fields = ('service',)

# Custom User Admin เพื่อเพิ่มฟิลด์ last_login
class CustomUserAdmin(BaseUserAdmin):
    inlines = (UserProfileInline,)
    list_display = BaseUserAdmin.list_display + ('last_login',)
    readonly_fields = ('last_login',)

# ยกเลิกการลงทะเบียน User admin เริ่มต้น
admin.site.unregister(User)
# ลงทะเบียน Custom User admin ของเราแทน
admin.site.register(User, CustomUserAdmin)

# Admin สำหรับ StoreProfile
@admin.register(StoreProfile)
class StoreProfileAdmin(admin.ModelAdmin):
    # เพิ่ม 'status' เข้าไปใน list_display และ list_filter
    list_display = ('user', 'store_name', 'store_phone', 'store_email', 'status', 'created_at')
    list_filter = ('status', 'created_at',)
    search_fields = ('store_name', 'store_phone', 'store_email', 'user__username')
    readonly_fields = ('created_at',)
    inlines = [ServiceInline, CustomerInline]  # เพิ่ม Inline เพื่อแสดงบริการและลูกค้า

    # เพิ่ม Action สำหรับอนุมัติร้านค้า
    actions = ['approve_stores']

    def approve_stores(self, request, queryset):
        # ตั้งค่าสถานะของร้านค้าที่เลือกเป็น 'approved'
        updated_count = queryset.update(status='approved')
        self.message_user(request, f'{updated_count} ร้านค้าถูกอนุมัติแล้ว')
    approve_stores.short_description = "อนุมัติร้านค้าที่เลือก"

# Admin สำหรับ Service
@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ('store', 'service_name', 'price', 'promotion')
    list_filter = ('store',)
    search_fields = ('service_name',)

# Admin สำหรับ Customer
@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ('store', 'customer_name', 'customer_phone', 'customer_email', 'visit_date')
    list_filter = ('store',)
    search_fields = ('customer_name', 'customer_phone')

# Admin สำหรับ Sale
@admin.register(Sale)
class SaleAdmin(admin.ModelAdmin):
    list_display = ('store', 'customer', 'sale_date', 'total_price')
    list_filter = ('store', 'sale_date')
    date_hierarchy = 'sale_date'
    inlines = [SaleItemInline]

# Admin สำหรับ SaleItem
@admin.register(SaleItem)
class SaleItemAdmin(admin.ModelAdmin):
    list_display = ('sale', 'service', 'quantity', 'price_at_sale')
    list_filter = ('sale', 'service')
    search_fields = ('sale__id', 'service__service_name')
