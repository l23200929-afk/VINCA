from django.urls import path
from . import views

urlpatterns = [
    # Vistas de Cliente
    path('', views.home, name='home'),
    path('productos/', views.productos, name='productos'),
    path('categorias/', views.categorias, name='categorias'),
    path('detalle/', views.detalle, name='detalle'),
    path('detalle/<int:producto_id>/', views.detalle, name='detalle_producto'),

# Carrito, Compra y Pedidos del Cliente
    path('carrito/', views.carrito, name='carrito'),
    path('carrito/agregar/<int:producto_id>/', views.agregar_carrito, name='agregar_carrito'),
    path('carrito/eliminar/<str:item_key>/', views.eliminar_carrito, name='eliminar_carrito'),
    path('procesar-compra/', views.procesar_compra, name='procesar_compra'),
    path('confirmacion/<int:pedido_id>/', views.confirmacion, name='confirmacion'),
    path('mis-pedidos/', views.mis_pedidos, name='mis_pedidos'),

    # Autenticación
    path('contacto/', views.contacto, name='contacto'),
    path('nosotros/', views.nosotros, name='nosotros'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('registro/', views.registro, name='registro'),

    # Panel de Administración Propio (Solo Superusuario / Staff)
    path('panel-admin/', views.admin_panel, name='admin_panel'),
    path('gestionar-productos/', views.gestionar_productos, name='gestionar_productos'),
    path('gestionar-productos/crear/', views.crear_producto, name='crear_producto'),
    path('gestionar-productos/editar/<int:producto_id>/', views.editar_producto, name='editar_producto'),
    path('gestionar-productos/eliminar/<int:producto_id>/', views.eliminar_producto, name='eliminar_producto'),
    path('gestionar-categorias/crear/', views.crear_categoria, name='crear_categoria'),
    path('gestionar-categorias/eliminar/<int:categoria_id>/', views.eliminar_categoria, name='eliminar_categoria'),
    path('pedidos/', views.pedidos, name='pedidos'),
    path('pedidos/estatus/<int:pedido_id>/', views.cambiar_estatus_pedido, name='cambiar_estatus_pedido'),
    path('clientes/', views.clientes, name='clientes'),

   
]