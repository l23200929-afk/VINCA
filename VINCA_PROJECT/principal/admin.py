from django.contrib import admin
from django.contrib.auth.models import User
from django.contrib.auth.admin import UserAdmin
from django.utils.html import format_html
from .models import Categoria, Producto, PerfilCliente, HistorialSesion

admin.site.site_header = "Cafetería VINCA - Administración"
admin.site.site_title = "Admin Cafetería VINCA"
admin.site.index_title = "Gestión del Menú, Imágenes y Usuarios Registrados"


@admin.register(Categoria)
class CategoriaAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'orden', 'cantidad_productos')
    list_editable = ('orden',)
    search_fields = ('nombre',)

    @admin.display(description="Productos registrados")
    def cantidad_productos(self, obj):
        return obj.productos.count()


@admin.register(Producto)
class ProductoAdmin(admin.ModelAdmin):
    list_display = ('miniatura', 'nombre', 'categoria', 'precio', 'disponible', 'destacado', 'fecha_actualizacion')
    list_display_links = ('miniatura', 'nombre')
    list_filter = ('categoria', 'disponible', 'destacado')
    list_editable = ('precio', 'disponible', 'destacado')
    search_fields = ('nombre', 'descripcion')
    readonly_fields = ('vista_previa_imagen', 'fecha_creacion', 'fecha_actualizacion')

    fieldsets = (
        ('Datos del Producto', {
            'fields': ('nombre', 'categoria', 'descripcion', 'precio')
        }),
        ('Fotografía del Producto', {
            'fields': ('imagen', 'vista_previa_imagen')
        }),
        ('Visibilidad en la Tienda', {
            'fields': ('disponible', 'destacado')
        }),
        ('Registro', {
            'fields': ('fecha_creacion', 'fecha_actualizacion'),
            'classes': ('collapse',)
        }),
    )

    @admin.display(description="Imagen")
    def miniatura(self, obj):
        if obj.imagen:
            return format_html(
                '<img src="{}" style="width: 52px; height: 52px; object-fit: cover; border-radius: 6px; border: 1px solid #d0b8a8;" />',
                obj.imagen.url
            )
        return "Sin foto"

    @admin.display(description="Vista previa actual")
    def vista_previa_imagen(self, obj):
        if obj.imagen:
            return format_html(
                '<img src="{}" style="max-width: 240px; max-height: 240px; object-fit: cover; border-radius: 8px; box-shadow: 0 2px 6px rgba(0,0,0,0.15);" />',
                obj.imagen.url
            )
        return "Selecciona una imagen arriba y guarda el producto para verla aquí."


class PerfilClienteInline(admin.StackedInline):
    model = PerfilCliente
    can_delete = False
    verbose_name = "Datos adicionales del cliente"


admin.site.unregister(User)


@admin.register(User)
class UsuarioPersonalizadoAdmin(UserAdmin):
    inlines = (PerfilClienteInline,)
    list_display = (
        'username',
        'nombre_completo',
        'email',
        'telefono_cliente',
        'date_joined',
        'last_login',
        'cantidad_accesos',
        'is_staff',
        'is_active',
    )
    list_filter = ('is_staff', 'is_active', 'date_joined', 'last_login')
    search_fields = ('username', 'first_name', 'last_name', 'email', 'perfil__telefono')
    ordering = ('-last_login', '-date_joined')

    @admin.display(description="Nombre Completo")
    def nombre_completo(self, obj):
        nombre = f"{obj.first_name} {obj.last_name}".strip()
        return nombre if nombre else "-"

    @admin.display(description="Teléfono")
    def telefono_cliente(self, obj):
        perfil = getattr(obj, 'perfil', None)
        return perfil.telefono if perfil and perfil.telefono else "-"

    @admin.display(description="Inicios de sesión")
    def cantidad_accesos(self, obj):
        return obj.inicios_sesion.count()


@admin.register(HistorialSesion)
class HistorialSesionAdmin(admin.ModelAdmin):
    list_display = ('usuario', 'nombre_usuario', 'correo_usuario', 'fecha_hora', 'direccion_ip')
    list_filter = ('fecha_hora', 'usuario')
    search_fields = ('usuario__username', 'usuario__email', 'usuario__first_name', 'direccion_ip')
    readonly_fields = ('usuario', 'fecha_hora', 'direccion_ip')

    @admin.display(description="Nombre")
    def nombre_usuario(self, obj):
        return f"{obj.usuario.first_name} {obj.usuario.last_name}".strip() or obj.usuario.username

    @admin.display(description="Correo")
    def correo_usuario(self, obj):
        return obj.usuario.email or "-"

    def has_add_permission(self, request):
        return False
