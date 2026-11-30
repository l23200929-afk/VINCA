from django.db import models
from django.contrib.auth.models import User
from django.contrib.auth.signals import user_logged_in
from django.db.models.signals import post_save
from django.dispatch import receiver


class Categoria(models.Model):
    nombre = models.CharField(max_length=100, unique=True, verbose_name="Nombre de la categoría")
    descripcion = models.TextField(blank=True, verbose_name="Descripción")
    orden = models.PositiveIntegerField(default=0, verbose_name="Orden de aparición")

    class Meta:
        verbose_name = "Categoría del Menú"
        verbose_name_plural = "Categorías del Menú"
        ordering = ['orden', 'nombre']

    def __str__(self):
        return self.nombre


class Producto(models.Model):
    nombre = models.CharField(max_length=150, verbose_name="Nombre del producto")
    categoria = models.ForeignKey(
        Categoria,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='productos',
        verbose_name="Categoría"
    )
    descripcion = models.TextField(blank=True, verbose_name="Descripción o ingredientes")
    precio = models.DecimalField(max_digits=8, decimal_places=2, verbose_name="Precio (MXN)")
    imagen = models.ImageField(
        upload_to='productos/',
        blank=True,
        null=True,
        verbose_name="Imagen del producto"
    )
    es_contable = models.BooleanField(
        default=False,
        verbose_name="¿Es producto contable? (Se descuenta del inventario)"
    )
    stock = models.PositiveIntegerField(
        default=0,
        verbose_name="Cantidad en inventario (solo si es contable)"
    )
    disponible = models.BooleanField(default=True, verbose_name="Disponible en el menú")
    destacado = models.BooleanField(default=False, verbose_name="Destacado en inicio")
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    fecha_actualizacion = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Producto del Menú"
        verbose_name_plural = "Productos del Menú"
        ordering = ['categoria__orden', 'nombre']

    def __str__(self):
        return f"{self.nombre} (${self.precio} MXN)"


class Pedido(models.Model):
    ESTADOS = [
        ('PENDIENTE', 'Pendiente'),
        ('PREPARACION', 'En Preparación'),
        ('LISTO', 'Listo para entregar'),
        ('ENTREGADO', 'Entregado'),
        ('CANCELADO', 'Cancelado'),
    ]

    cliente = models.ForeignKey(User, on_delete=models.CASCADE, related_name='pedidos')
    fecha_pedido = models.DateTimeField(auto_now_add=True)
    total = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    estatus = models.CharField(max_length=20, choices=ESTADOS, default='PENDIENTE')
    notas = models.CharField(max_length=255, blank=True, verbose_name="Modalidad / Notas")

    class Meta:
        ordering = ['-fecha_pedido']

    def __str__(self):
        return f"Pedido #{self.id} - {self.cliente.username}"


class DetallePedido(models.Model):
    pedido = models.ForeignKey(Pedido, on_delete=models.CASCADE, related_name='detalles')
    producto = models.ForeignKey(Producto, on_delete=models.SET_NULL, null=True)
    nombre_producto = models.CharField(max_length=150)
    personalizacion = models.CharField(max_length=150, blank=True)
    precio_unitario = models.DecimalField(max_digits=8, decimal_places=2)
    cantidad = models.PositiveIntegerField(default=1)
    subtotal = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        return f"{self.cantidad}x {self.nombre_producto} (Pedido #{self.pedido.id})"


class PerfilCliente(models.Model):
    usuario = models.OneToOneField(User, on_delete=models.CASCADE, related_name='perfil')
    telefono = models.CharField(max_length=20, blank=True)

    def __str__(self):
        return f"Perfil de {self.usuario.username}"


class HistorialSesion(models.Model):
    usuario = models.ForeignKey(User, on_delete=models.CASCADE, related_name='inicios_sesion')
    fecha_hora = models.DateTimeField(auto_now_add=True)
    direccion_ip = models.GenericIPAddressField(null=True, blank=True)

    class Meta:
        ordering = ['-fecha_hora']


@receiver(post_save, sender=User)
def crear_o_guardar_perfil_usuario(sender, instance, created, **kwargs):
    if created:
        PerfilCliente.objects.get_or_create(usuario=instance)


@receiver(user_logged_in)
def registrar_inicio_sesion(sender, request, user, **kwargs):
    ip = request.META.get('REMOTE_ADDR') if request else None
    HistorialSesion.objects.create(usuario=user, direccion_ip=ip)