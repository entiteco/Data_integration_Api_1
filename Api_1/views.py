from django.shortcuts import render
import json
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from .models import Product, UserPermission  # 1. IMPORTATION MANQUANTE CORRIGÉE
from django.core.paginator import Paginator, EmptyPage

# --- Vues de test (inchangées) ---
def test_json_view(request):
    data = {
        'name': 'John Doe',
        'age': 30,
        'location': 'New York',
        'is_active': True,
    }
    return JsonResponse(data)

@csrf_exempt
def post_json_view(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            user_name = data.get('user')
            if user_name is None:
                return JsonResponse({'error': 'Missing "user" key in body'}, status=400)
            response_data = {
                'name': user_name,
                'age': 30,
                'location': 'New York',
                'is_active': True,
            }
            return JsonResponse(response_data)
        except json.JSONDecodeError:
            return JsonResponse({'error': 'Invalid JSON format'}, status=400)
    else:
        return JsonResponse({'error': 'Only POST method is allowed'}, status=405)

# --- Vues du Modèle "Product" (Corrigées avec Permissions) ---

@csrf_exempt
def product_list_create(request):
    """
    Handles:
    - GET: Returns a paginated list of all products. (Requires 'view_products' permission)
    - POST: Adds a new product to the table. (Requires 'add_products' permission)
    """
    
    if not request.user.is_authenticated:
        return JsonResponse({'error': 'Authentication required'}, status=401)

    if request.method == 'GET':
        if not request.user.is_superuser and \
           not UserPermission.objects.filter(user=request.user, permission='view_products').exists():
            return JsonResponse({'error': 'You do not have permission to view products.'}, status=403)
        
        # --- PAGINATION LOGIC STARTS HERE ---
        
        # 1. Get the page number from the URL, default to 1
        page_number = request.GET.get('page', 1)
        
        # 2. Define the page size (max 3 per page)
        page_size = 3
        
        # 3. Get all products, order them so the pagination is consistent
        all_products = Product.objects.all().order_by('id')
        
        # 4. Create the Paginator object
        paginator = Paginator(all_products, page_size)

        try:
            # 5. Get the requested page
            page_obj = paginator.page(page_number)
        except EmptyPage:
            # If the page is out of range, return a 404
            return JsonResponse({'error': 'Page not found'}, status=404)

        # 6. Convert the page's objects to a list of dicts
        # We manually build the list to convert Decimal('price') to a string
        results_list = []
        for product in page_obj.object_list:
            results_list.append({
                'id': product.id,
                'name': product.name,
                'price': str(product.price), # Convert Decimal to string
                'description': product.description
            })
        
        # 7. Build the final response
        response = {
            'count': paginator.count, # Total number of products
            'total_pages': paginator.num_pages, # Total number of pages
            'current_page': page_obj.number,
            'has_next': page_obj.has_next(),
            'has_previous': page_obj.has_previous(),
            'results': results_list # The 3 products for this page
        }
        
        return JsonResponse(response)
        
        # --- PAGINATION LOGIC ENDS HERE ---
    
    elif request.method == 'POST':
        # ... (your POST logic remains exactly the same) ...
        # --- PERMISSION CHECK ---
        if not request.user.is_superuser and \
           not UserPermission.objects.filter(user=request.user, permission='add_products').exists():
            return JsonResponse({'error': 'You do not have permission to add products.'}, status=403)
        # --------------------------
        try:
            data = json.loads(request.body)
            new_product = Product.objects.create(
                name=data.get('name'),
                price=data.get('price'),
                description=data.get('description')
            )
            response_data = {
                'id': new_product.id,
                'name': new_product.name,
                'price': str(new_product.price),
                'description': new_product.description,
                'created_at': new_product.created_at
            }
            return JsonResponse(response_data, status=201)
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=400)
            
    else:
        return JsonResponse({'error': 'Method not allowed'}, status=405)


def get_most_expensive_product(request):
    """
    Handles GET request. (Requires 'view_expensive_product' permission)
    """
    if not request.user.is_authenticated:
        return JsonResponse({'error': 'Authentication required'}, status=401)

    if request.method == 'GET':
        # VÉRIFICATION DE PERMISSION
        if not request.user.is_superuser and \
           not UserPermission.objects.filter(user=request.user, permission='view_expensive_product').exists():
            return JsonResponse({'error': 'Permission denied.'}, status=403)
        
        try:
            product = Product.objects.order_by('-price').values().first()
            if product:
                return JsonResponse(product)
            else:
                return JsonResponse({'error': 'No products found'}, status=404)
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)
    else:
        return JsonResponse({'error': 'Only GET method is allowed'}, status=405)


@csrf_exempt
def product_detail_view(request, pk):
    """
    Handles:
    - GET: Retrieve a product. (Requires 'view_products' permission)
    - PUT: Update a product. (Requires 'edit_products' permission)
    - DELETE: Delete a product. (Requires 'edit_products' permission)
    """
    if not request.user.is_authenticated:
        return JsonResponse({'error': 'Authentication required'}, status=401)

    try:
        product = Product.objects.get(pk=pk)
    except Product.DoesNotExist:
        return JsonResponse({'error': 'Product not found'}, status=404)

    if request.method == 'GET':
        # VÉRIFICATION DE PERMISSION
        if not request.user.is_superuser and \
           not UserPermission.objects.filter(user=request.user, permission='view_products').exists():
            return JsonResponse({'error': 'You do not have permission to view products.'}, status=403)
        
        # 6. CORRECTION : Dictionnaire de données complet
        data = {
            'id': product.id,
            'name': product.name,
            'price': str(product.price),
            'description': product.description,
            'created_at': product.created_at,
            'updated_at': product.updated_at
        }
        return JsonResponse(data)

    elif request.method == 'PUT':
        # VÉRIFICATION DE PERMISSION
        if not request.user.is_superuser and \
           not UserPermission.objects.filter(user=request.user, permission='edit_products').exists():
            return JsonResponse({'error': 'You do not have permission to update products.'}, status=403)
        
        # 7. CORRECTION : Logique PUT complète
        try:
            data = json.loads(request.body)
            product.name = data.get('name', product.name)
            product.price = data.get('price', product.price)
            product.description = data.get('description', product.description)
            product.save() # Sauvegarde les modifications
            
            response_data = {
                'id': product.id,
                'name': product.name,
                'price': str(product.price),
                'description': product.description,
                'updated_at': product.updated_at
            }
            return JsonResponse(response_data)
        except json.JSONDecodeError:
            return JsonResponse({'error': 'Invalid JSON format'}, status=400)
        except Exception as e:
            return JsonResponse({'error': f'Could not update product: {str(e)}'}, status=400)
            
    elif request.method == 'DELETE':
        # VÉRIFICATION DE PERMISSION
        if not request.user.is_superuser and \
           not UserPermission.objects.filter(user=request.user, permission='edit_products').exists():
            # 8. CORRECTION : Code invalide supprimé et remplacé
            return JsonResponse({'error': 'You do not have permission to delete products.'}, status=403)
        
        product.delete()
        return JsonResponse({'message': 'Product deleted successfully'}, status=204) # 204 No Content

    else:
        return JsonResponse({'error': 'Method not allowed'}, status=405)