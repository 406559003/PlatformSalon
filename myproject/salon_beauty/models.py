# salon_beauty/models.py
from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.utils import timezone

# โมเดลสำหรับ UserProfile
class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='user_profile')
    # เพิ่มฟิลด์สำหรับ UserProfile ได้ที่นี่
    # ...

    class Meta:
        verbose_name = "โปรไฟล์ผู้ใช้"
        verbose_name_plural = "โปรไฟล์ผู้ใช้"

    def __str__(self):
        return self.user.username

@receiver(post_save, sender=User)
def create_or_update_user_profile(sender, instance, created, **kwargs):
    if created:
        UserProfile.objects.get_or_create(user=instance)
    else:
        instance.user_profile.save()

# โมเดลสำหรับโปรไฟล์ร้านค้า
class StoreProfile(models.Model):
    STORE_STATUS_CHOICES = [
        ('pending', 'รอการอนุมัติ'),
        ('approved', 'อนุมัติแล้ว'),
        ('rejected', 'ไม่อนุมัติ'),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='store_profile')
    store_name = models.CharField(max_length=255, verbose_name="ชื่อร้านค้า")
    store_address = models.TextField(verbose_name="ที่อยู่ร้านค้า")
    store_phone = models.CharField(max_length=20, verbose_name="เบอร์โทรศัพท์")
    store_email = models.EmailField(verbose_name="อีเมลร้านค้า")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="วันที่สร้าง")
    status = models.CharField(
        max_length=10,
        choices=STORE_STATUS_CHOICES,
        default='pending',
        verbose_name="สถานะร้านค้า"
    )

    class Meta:
        verbose_name = "โปรไฟล์ร้านค้า"
        verbose_name_plural = "โปรไฟล์ร้านค้า"

    def __str__(self):
        return self.store_name

# โมเดลสำหรับเก็บข้อมูลลูกค้าของแต่ละร้านค้า
class Customer(models.Model):
    store = models.ForeignKey(StoreProfile, on_delete=models.CASCADE, related_name='customers', verbose_name="ร้านค้า")
    customer_name = models.CharField(max_length=100, verbose_name="ชื่อลูกค้า")
    customer_phone = models.CharField(max_length=20, verbose_name="เบอร์โทรศัพท์ลูกค้า")
    customer_email = models.EmailField(blank=True, null=True, verbose_name="อีเมลลูกค้า")
    visit_date = models.DateTimeField(auto_now_add=True, verbose_name="วันที่เข้าใช้บริการ")

    class Meta:
        verbose_name = "ลูกค้า"
        verbose_name_plural = "ลูกค้า"

    def __str__(self):
        return f"{self.customer_name} - {self.store.store_name}"

# โมเดลสำหรับเก็บข้อมูลบริการของแต่ละร้าน
class Service(models.Model):
    store = models.ForeignKey(StoreProfile, on_delete=models.CASCADE, related_name='services', verbose_name="ร้านค้า")
    service_name = models.CharField(max_length=255, verbose_name="ชื่อบริการ")
    description = models.TextField(blank=True, verbose_name="รายละเอียด")
    price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="ราคา")
    promotion = models.CharField(max_length=255, blank=True, verbose_name="โปรโมชั่น")

    class Meta:
        verbose_name = "บริการ"
        verbose_name_plural = "บริการ"

    def __str__(self):
        return f"{self.store.store_name} - {self.service_name}"

# โมเดลสำหรับบันทึกการขายสินค้า/บริการ
class Sale(models.Model):
    store = models.ForeignKey(StoreProfile, on_delete=models.CASCADE, related_name='sales', verbose_name="ร้านค้า")
    customer = models.ForeignKey(Customer, on_delete=models.SET_NULL, null=True, blank=True, related_name='sales', verbose_name="ลูกค้า")
    sale_date = models.DateTimeField(auto_now_add=True, verbose_name="วันที่ขาย")
    
    # สามารถเพิ่มรายการสินค้า/บริการที่ขายได้
    items_sold = models.ManyToManyField(Service, through='SaleItem', verbose_name="รายการที่ขาย")
    
    total_price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="ราคารวม")

    class Meta:
        verbose_name = "รายการขาย"
        verbose_name_plural = "รายการขาย"

    def __str__(self):
        return f"Sale ID: {self.id} for {self.store.store_name} on {self.sale_date.strftime('%Y-%m-%d')}"

# โมเดลกลางสำหรับเชื่อมโยง Sale กับ Service (กรณีมีหลายบริการในหนึ่งรายการขาย)
class SaleItem(models.Model):
    sale = models.ForeignKey(Sale, on_delete=models.CASCADE, verbose_name="รายการขาย")
    service = models.ForeignKey(Service, on_delete=models.CASCADE, verbose_name="บริการ")
    quantity = models.PositiveIntegerField(default=1, verbose_name="จำนวน")
    price_at_sale = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="ราคา ณ เวลาขาย")

    class Meta:
        verbose_name = "รายละเอียดรายการขาย"
        verbose_name_plural = "รายละเอียดรายการขาย"
