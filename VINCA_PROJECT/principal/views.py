from decimal import Decimal
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.models import User
from django.contrib import messages
from django.db import transaction
from .models import Producto, Categoria, Pedido, DetallePedido
from .forms import RegistroClienteForm, ProductoForm, CategoriaForm


def es_admin(user):
    return user.is_authenticated and (user.is_staff or user.is_superuser)


# --- VISTAS DE CLIENTE ---

def home(request):
    categorias = Categoria.objects.all()
    productos_destacados = Producto.objects.filter(disponible=True, destacado=True)[:6]
    if not productos_destacados:
        productos_destacados = Producto.objects.filter(disponible=True)[:6]
    return render(request, "principal/home.html", {
        'categorias': categorias,
        'productos_destacados': productos_destacados,
    })


def productos(request):
    categoria_id = request.GET.get('categoria')
    categorias = Categoria.objects.all()
    lista_productos = Producto.objects.filter(disponible=True).select_related('categoria')

    categoria_seleccionada = None
    if categoria_id and categoria_id.isdigit():
        categoria_seleccionada = int(categoria_id)
        lista_productos = lista_productos.filter(categoria_id=categoria_seleccionada)

    return render(request, "principal/productos.html", {
        'productos': lista_productos,
        'categorias': categorias,
        'categoria_seleccionada': categoria_seleccionada,
    })


def categorias(request):
    lista_categorias = Categoria.objects.prefetch_related('productos').all()
    return render(request, "principal/categorias.html", {
        'categorias': lista_categorias,
    })


def detalle(request, producto_id=None):
    if producto_id:
        producto = get_object_or_404(Producto, id=producto_id, disponible=True)
    else:
        producto = Producto.objects.filter(disponible=True).first()
    return render(request, "principal/detalle.html", {
        'producto': producto,
    })


# --- CARRITO, COMPRA Y SEGUIMIENTO DE PEDIDOS ---

def agregar_carrito(request, producto_id):
    producto = get_object_or_404(Producto, id=producto_id, disponible=True)
    carrito = request.session.get('carrito', {})

    tamano = request.POST.get('tamano')
    leche = request.POST.get('leche')
    notas_item = request.POST.get('notas_item', '').strip()
    cantidad = int(request.POST.get('cantidad', 1))

    if producto.es_contable and cantidad > producto.stock:
        messages.error(request, f"Solo quedan {producto.stock} unidades disponibles de {producto.nombre}.")
        return redirect('detalle_producto', producto_id=producto.id)

    precio_extra = 0
    if tamano and leche:
        if 'Mediano' in tamano:
            precio_extra += 10
        elif 'Grande' in tamano:
            precio_extra += 18

        if 'Almendra' in leche or 'Avena' in leche:
            precio_extra += 8

        personalizacion = f"{tamano}, {leche}"
    else:
        personalizacion = notas_item if notas_item else "Porción estándar"

    precio_unitario = float(producto.precio) + precio_extra
    item_key = f"{producto_id}_{personalizacion}"

    if item_key in carrito:
        nueva_cant = carrito[item_key]['cantidad'] + cantidad
        if producto.es_contable and nueva_cant > producto.stock:
            messages.error(request, f"No puedes agregar más de {producto.stock} unidades de {producto.nombre}.")
            return redirect('carrito')
        carrito[item_key]['cantidad'] = nueva_cant
    else:
        carrito[item_key] = {
            'producto_id': producto.id,
            'nombre': producto.nombre,
            'personalizacion': personalizacion,
            'precio': precio_unitario,
            'cantidad': cantidad,
        }

    request.session['carrito'] = carrito
    request.session.modified = True
    messages.success(request, f"¡{producto.nombre} se agregó a tu carrito!")
    return redirect('carrito')


def eliminar_carrito(request, item_key):
    carrito = request.session.get('carrito', {})
    if item_key in carrito:
        del carrito[item_key]
        request.session['carrito'] = carrito
        request.session.modified = True
        messages.info(request, "Producto eliminado del carrito.")
    return redirect('carrito')


def carrito(request):
    carrito_sesion = request.session.get('carrito', {})
    items = []
    total = 0

    for key, datos in carrito_sesion.items():
        subtotal = datos['precio'] * datos['cantidad']
        total += subtotal
        items.append({
            'key': key,
            'nombre': datos['nombre'],
            'personalizacion': datos['personalizacion'],
            'precio': datos['precio'],
            'cantidad': datos['cantidad'],
            'subtotal': subtotal,
        })

    return render(request, "principal/carrito.html", {
        'items': items,
        'total': total,
    })


@transaction.atomic
def procesar_compra(request):
    if not request.user.is_authenticated:
        messages.warning(request, "Debes iniciar sesión o registrarte para confirmar tu pedido.")
        return redirect('login')

    carrito_sesion = request.session.get('carrito', {})
    if not carrito_sesion:
        messages.error(request, "Tu carrito está vacío.")
        return redirect('productos')

    notas = request.POST.get('notas', 'Para recoger en barra')
    total_pedido = Decimal('0.00')

    for key, datos in carrito_sesion.items():
        prod = get_object_or_404(Producto, id=datos['producto_id'])
        if prod.es_contable and prod.stock < datos['cantidad']:
            messages.error(request, f"Stock insuficiente para {prod.nombre}. Disponibles: {prod.stock}.")
            return redirect('carrito')

    pedido = Pedido.objects.create(
        cliente=request.user,
        notas=notas,
        estatus='PENDIENTE'
    )

    for key, datos in carrito_sesion.items():
        prod = get_object_or_404(Producto, id=datos['producto_id'])
        precio_u = Decimal(str(datos['precio']))
        cant = int(datos['cantidad'])
        subtotal = precio_u * cant
        total_pedido += subtotal

        DetallePedido.objects.create(
            pedido=pedido,
            producto=prod,
            nombre_producto=prod.nombre,
            personalizacion=datos['personalizacion'],
            precio_unitario=precio_u,
            cantidad=cant,
            subtotal=subtotal
        )

        if prod.es_contable:
            prod.stock = max(0, prod.stock - cant)
            if prod.stock == 0:
                prod.disponible = False
            prod.save()

    pedido.total = total_pedido
    pedido.save()

    request.session['carrito'] = {}
    request.session.modified = True

    messages.success(request, f"¡Pedido #{pedido.id} registrado con éxito!")
    return redirect('confirmacion', pedido_id=pedido.id)


@login_required(login_url='login')
def confirmacion(request, pedido_id):
    pedido = get_object_or_404(Pedido, id=pedido_id, cliente=request.user)
    return render(request, "principal/confirmacion.html", {'pedido': pedido})


@login_required(login_url='login')
def mis_pedidos(request):
    lista_pedidos = Pedido.objects.filter(cliente=request.user).prefetch_related('detalles').order_by('-fecha_pedido')
    return render(request, "principal/mis_pedidos.html", {
        'pedidos': lista_pedidos,
    })


# --- AUTENTICACIÓN ---

def login_view(request):
    if request.user.is_authenticated:
        if request.user.is_staff or request.user.is_superuser:
            return redirect('admin_panel')
        return redirect('home')

    error = None
    if request.method == 'POST':
        identificador = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')

        username_real = identificador
        if '@' in identificador:
            usuario_por_correo = User.objects.filter(email__iexact=identificador).first()
            if usuario_por_correo:
                username_real = usuario_por_correo.username

        user = authenticate(request, username=username_real, password=password)
        if user is not None:
            login(request, user)
            if user.is_staff or user.is_superuser:
                messages.success(request, f"Bienvenido al Panel Administrativo, {user.username}.")
                return redirect('admin_panel')
            messages.success(request, f"¡Bienvenido de nuevo, {user.first_name or user.username}!")
            if request.session.get('carrito'):
                return redirect('carrito')
            return redirect('home')
        else:
            error = "Usuario/correo o contraseña incorrectos."

    return render(request, "principal/login.html", {'error': error})


def logout_view(request):
    logout(request)
    messages.info(request, "Has cerrado sesión correctamente.")
    return redirect('home')


def registro(request):
    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':
        form = RegistroClienteForm(request.POST)
        if form.is_valid():
            usuario = form.save()
            login(request, usuario)
            messages.success(request, f"¡Cuenta creada! Bienvenido, {usuario.first_name}.")
            if request.session.get('carrito'):
                return redirect('carrito')
            return redirect('home')
    else:
        form = RegistroClienteForm()

    return render(request, "principal/registro.html", {'form': form})


# --- PANEL DE ADMINISTRACIÓN PROPIO ---

@user_passes_test(es_admin, login_url='login')
def admin_panel(request):
    total_productos = Producto.objects.count()
    total_usuarios = User.objects.filter(is_staff=False).count()
    pedidos_pendientes = Pedido.objects.filter(estatus__in=['PENDIENTE', 'PREPARACION']).count()
    ventas_totales = sum(p.total for p in Pedido.objects.exclude(estatus='CANCELADO'))
    ultimos_pedidos = Pedido.objects.select_related('cliente').prefetch_related('detalles')[:5]

    return render(request, "principal/admin.html", {
        'total_productos': total_productos,
        'total_usuarios': total_usuarios,
        'pedidos_pendientes': pedidos_pendientes,
        'ventas_totales': ventas_totales,
        'ultimos_pedidos': ultimos_pedidos,
    })


@user_passes_test(es_admin, login_url='login')
def gestionar_productos(request):
    lista_productos = Producto.objects.select_related('categoria').all()
    lista_categorias = Categoria.objects.all()
    return render(request, "principal/gestionar_productos.html", {
        'productos': lista_productos,
        'categorias': lista_categorias,
    })


@user_passes_test(es_admin, login_url='login')
def crear_producto(request):
    if request.method == 'POST':
        form = ProductoForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, "Producto creado y añadido al menú.")
            return redirect('gestionar_productos')
    else:
        form = ProductoForm()
    return render(request, "principal/form_producto.html", {'form': form, 'titulo': 'Nuevo Producto'})


@user_passes_test(es_admin, login_url='login')
def editar_producto(request, producto_id):
    producto = get_object_or_404(Producto, id=producto_id)
    if request.method == 'POST':
        form = ProductoForm(request.POST, request.FILES, instance=producto)
        if form.is_valid():
            prod = form.save(commit=False)
            if prod.es_contable and prod.stock > 0:
                prod.disponible = True
            prod.save()
            messages.success(request, f"Producto '{producto.nombre}' actualizado.")
            return redirect('gestionar_productos')
    else:
        form = ProductoForm(instance=producto)
    return render(request, "principal/form_producto.html", {'form': form, 'titulo': f'Editar: {producto.nombre}'})


@user_passes_test(es_admin, login_url='login')
def eliminar_producto(request, producto_id):
    producto = get_object_or_404(Producto, id=producto_id)
    if request.method == 'POST':
        nombre = producto.nombre
        producto.delete()
        messages.info(request, f"Producto '{nombre}' eliminado.")
    return redirect('gestionar_productos')


@user_passes_test(es_admin, login_url='login')
def crear_categoria(request):
    if request.method == 'POST':
        form = CategoriaForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Categoría creada.")
            return redirect('gestionar_productos')
    else:
        form = CategoriaForm()
    return render(request, "principal/form_producto.html", {'form': form, 'titulo': 'Nueva Categoría'})


@user_passes_test(es_admin, login_url='login')
def eliminar_categoria(request, categoria_id):
    cat = get_object_or_404(Categoria, id=categoria_id)
    if request.method == 'POST':
        cat.delete()
        messages.info(request, "Categoría eliminada.")
    return redirect('gestionar_productos')


@user_passes_test(es_admin, login_url='login')
def pedidos(request):
    lista_pedidos = Pedido.objects.select_related('cliente', 'cliente__perfil').prefetch_related('detalles').all()
    return render(request, "principal/pedidos.html", {'pedidos': lista_pedidos})


@user_passes_test(es_admin, login_url='login')
def cambiar_estatus_pedido(request, pedido_id):
    pedido = get_object_or_404(Pedido, id=pedido_id)
    if request.method == 'POST':
        nuevo_estatus = request.POST.get('estatus')
        if nuevo_estatus in dict(Pedido.ESTADOS):
            pedido.estatus = nuevo_estatus
            pedido.save()
            messages.success(request, f"Pedido #{pedido.id} actualizado a {pedido.get_estatus_display()}.")
    return redirect('pedidos')


@user_passes_test(es_admin, login_url='login')
def clientes(request):
    usuarios_registrados = User.objects.select_related('perfil').order_by('-date_joined')
    return render(request, "principal/clientes.html", {'usuarios': usuarios_registrados})


def contacto(request):
    return render(request, "principal/contacto.html")


def nosotros(request):
    return render(request, "principal/nosotros.html")