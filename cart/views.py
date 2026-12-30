# from django.shortcuts import render,get_object_or_404
# from .cart import Cart
# from store.models import Product
# from django.http import JsonResponse

# # Create your views here.
# def cart_summary(request):
#     #Get the cart
#     cart = Cart(request)
#     cart_products = cart.get_prods
#     quantites = cart.get_quants
#     return render(request,"cart_summary.html",{"cart_products":cart_products,"quantites":quantites})

# def cart_add(request):
#     #Get the Cart
#     cart = Cart(request)
#     #test for POST
#     if request.POST.get('action')=='post':
#         #Get Stuff
#         product_id = int(request.POST.get('product_id'))
#         product_qty = int(request.POST.get('product_qty'))
#         # lookup product in DB
#         product = get_object_or_404(Product,id=product_id)

#         #save to session
#         cart.add(product=product,quantity=product_qty)

#         #Get Cart Quantity 
#         cart_quantity = cart.__len__()

#         #Return response
#         response = JsonResponse({'qty':cart_quantity})
#         return response
    
# def cart_delete(request):
#     pass    

# def cart_update(request):

#     cart = Cart(request)
#     if request.POST.get('action')=='post':
#         #Get Stuff
#         product_id = int(request.POST.get('product_id'))
#         product_qty = int(request.POST.get('product_qty'))

#         cart.update(product=product_id,quantity=product_qty)

#         return JsonResponse({'qty':product_qty})
        


from django.http import JsonResponse
from django.shortcuts import get_object_or_404, render
from store.models import Product
from .cart import Cart
from django.contrib import messages


# def cart_summary(request):
#     cart = Cart(request)
#     cart_products = cart.get_prods()
#     quantites = cart.get_quants()
#     totals = cart.cart_total()
#     return render(
#         request,
#         "cart_summary.html",
#         {"cart_products": cart_products, "quantites": quantites, "totals": totals},
#     )

def cart_summary(request):
    cart = Cart(request)
    cart_products = cart.get_prods()
    quantites = cart.get_quants()
    totals = cart.cart_total()

    return render(
        request,
        "cart_summary.html",
        {
            "cart_products": cart_products,
            "quantites": quantites,
            "totals": totals,
        },
    )


# def cart_add(request):
#     cart = Cart(request)
#     if request.method == "POST" and request.POST.get("action") == "post":
#         try:
#             product_id = int(request.POST.get("product_id"))
#             product_qty = int(request.POST.get("product_qty", 1))
#         except (TypeError, ValueError):
#             return JsonResponse({"error": "Invalid product or quantity"}, status=400)

#         product = get_object_or_404(Product, id=product_id)
#         cart.add(product=product, quantity=product_qty)
#         messages.success(request, "Product Added to Cart")
#         return JsonResponse({"qty": len(cart)})
        
#     return JsonResponse({"error": "Invalid request"}, status=400)

def cart_add(request):
    cart = Cart(request)

    if request.method == "POST" and request.POST.get("action") == "post":
        try:
            product_id = int(request.POST.get("product_id"))
            product_qty = int(request.POST.get("product_qty", 1))
        except (TypeError, ValueError):
            return JsonResponse({"error": "Invalid product or quantity"}, status=400)

        product = get_object_or_404(Product, id=product_id)
        cart.add(product=product, quantity=product_qty)
        messages.success(request, "Product Added to Cart")
        return JsonResponse({"qty": len(cart)})

    return JsonResponse({"error": "Invalid request"}, status=400)


def cart_delete(request):
    cart = Cart(request)
    if request.method == "POST" and request.POST.get("action") == "post":
        try:
            product_id = int(request.POST.get("product_id"))
        except (TypeError, ValueError):
            return JsonResponse({"error": "Invalid product"}, status=400)

        cart.delete(product=product_id)
        messages.success(request, "Item deleted from shopping Cart")
        return JsonResponse({"product": product_id, "cart_qty": len(cart)})
    return JsonResponse({"error": "Invalid request"}, status=400)


def cart_update(request):
    cart = Cart(request)
    if request.method == "POST" and request.POST.get("action") == "post":
        try:
            product_id = int(request.POST.get("product_id"))
            product_qty = int(request.POST.get("product_qty"))
        except (TypeError, ValueError):
            return JsonResponse({"error": "Invalid product or quantity"}, status=400)

        cart.update(product=product_id, quantity=product_qty)
        messages.success(request, "Your Cart has been Updated")
        return JsonResponse({"qty": product_qty, "cart_qty": len(cart)})
    return JsonResponse({"error": "Invalid request"}, status=400)
