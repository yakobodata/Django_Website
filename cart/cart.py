from store.models import Product,Profile
from django.contrib import messages
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, render
import json
from decimal import Decimal


class Cart():
    def __init__(self, request):
        self.session = request.session
        #Get request 
        self.request = request

        cart = self.session.get('session_key')
        if cart is None:
            cart = self.session['session_key'] = {}
        self.cart = cart

    def db_add(self,product,quantity):
        #Add product to cart
        product_id = str(product)
        product_qty = str(quantity)
        #logic 
        if product_id in self.cart:
            pass
        else:
            # self.cart[product_id] = {'price': str(product.price)}
            self.cart[product_id] = int(product_qty)

        self.session.modified = True
    
        # Deal with Logged in User
        if self.request.user.is_authenticated:
            
            # Get the current user profile
            current_user = Profile.objects.filter(user__id=self.request.user.id)
            # carty = str(self.cart)
            # carty = carty.replace("\'", "\"")
            # # Save the carty to the Profile model
            # current_user.update(old_cart=str(carty))


            carty = json.dumps(self.cart)

            # Save the carty to the Profile model
            current_user.update(old_cart=carty)



    def add(self, product,quantity):
        #Add product to cart
        product_id = str(product.id)
        product_qty = str(quantity)
        #logic 
        if product_id in self.cart:
            pass
        else:
            # self.cart[product_id] = {'price': str(product.price)}
            self.cart[product_id] = int(product_qty)

        self.session.modified = True
    
        # Deal with Logged in User
        if self.request.user.is_authenticated:
            
            # Get the current user profile
            current_user = Profile.objects.filter(user__id=self.request.user.id)
            # carty = str(self.cart)
            # carty = carty.replace("\'", "\"")
            
            # # Save the carty to the Profile model
            # current_user.update(old_cart=str(carty))

            carty = json.dumps(self.cart)

            # Save the carty to the Profile model
            current_user.update(old_cart=carty)

    def cart_total(self):
        #Get product ids from cart
        product_ids = self.cart.keys()
        products = Product.objects.filter(id__in=product_ids)
        quantities = self.cart
        total = 0
        for key,value in quantities.items():
            #convert key string into into so we 
            key = int(key)
            for product in products:
                if product.id == key:
                    if product.is_sale:
                        total = total + (product.sale_price * value)
                    else:
                        total = total + (product.price * value)
        return total


    def __len__(self):
        return len(self.cart)


    def get_prods(self):
        # Get ids from Cart
        product_ids = self.cart.keys()
        #Use Ids to lookup products in database model
        products = Product.objects.filter(id__in=product_ids)

        return products

    def get_quants(self):
        quantities = self.cart
        return quantities


    def update(self, product, quantity):
        # Update the quantity of a product in the cart
        product_id = str(product)
        product_qty = int(quantity)
        
        #Get the cart
        ourcart = self.cart
        #Update Dictionary
        ourcart[product_id] = product_qty

        self.session.modified = True

        thing = self.cart

        # Deal with Logged in User
        if self.request.user.is_authenticated:
            
            # Get the current user profile
            current_user = Profile.objects.filter(user__id=self.request.user.id)
            # carty = str(self.cart)
            # carty = carty.replace("\'", "\"")
            
            # # Save the carty to the Profile model
            # current_user.update(old_cart=str(carty))

            carty = json.dumps(self.cart)

            # Save the carty to the Profile model
            current_user.update(old_cart=carty)
            
        return thing

    def delete(self, product):
        product_id = str(product)
        if product_id in self.cart:
            del self.cart[product_id]

        self.session.modified = True

        # Deal with Logged in User
        if self.request.user.is_authenticated:
            
            # Get the current user profile
            current_user = Profile.objects.filter(user__id=self.request.user.id)
            # carty = str(self.cart)
            # carty = carty.replace("\'", "\"")
            
            # # Save the carty to the Profile model
            # current_user.update(old_cart=str(carty))

            carty = json.dumps(self.cart)

            # Save the carty to the Profile model
            current_user.update(old_cart=carty)

























# import json
# from store.models import Product, Profile

# CART_SESSION_KEY = "session_key"


# class Cart:
#     def __init__(self, request):
#         self.request = request
#         self.session = request.session
#         cart = self.session.get(CART_SESSION_KEY)

#         if cart is None:
#             cart = {}
#             self.session[CART_SESSION_KEY] = cart

#         self.cart = cart

#     def _save_session(self):
#         self.session[CART_SESSION_KEY] = self.cart
#         self.session.modified = True

#     def _sync_profile_cart(self):
#         user = self.request.user
#         if not user.is_authenticated:
#             return

#         payload = json.dumps(self.cart)
#         Profile.objects.update_or_create(
#             user=user,
#             defaults={"old_cart": payload},
#         )

#     def add(self, product, quantity=1, replace_quantity=False):
#         product_id = str(product.id)
#         qty = max(1, int(quantity))

#         if product_id in self.cart and not replace_quantity:
#             self.cart[product_id] = int(self.cart[product_id]) + qty
#         else:
#             self.cart[product_id] = qty

#         self._save_session()
#         self._sync_profile_cart()

#     def update(self, product_id, quantity):
#         product_id = str(product_id)
#         qty = int(quantity)

#         if qty <= 0:
#             self.delete(product_id)
#             return

#         self.cart[product_id] = qty
#         self._save_session()
#         self._sync_profile_cart()

#     def delete(self, product_id):
#         product_id = str(product_id)
#         if product_id in self.cart:
#             del self.cart[product_id]
#             self._save_session()
#             self._sync_profile_cart()

#     def merge_old_cart(self, old_cart_data):
#         """Restore saved items on login without overwriting current guest items."""
#         if not old_cart_data:
#             return

#         data = json.loads(old_cart_data) if isinstance(old_cart_data, str) else old_cart_data
#         if not isinstance(data, dict):
#             return

#         for product_id, qty in data.items():
#             key = str(product_id)
#             if key not in self.cart:
#                 self.cart[key] = int(qty)

#         self._save_session()
#         self._sync_profile_cart()

#     def get_prods(self):
#         product_ids = [int(pid) for pid in self.cart.keys()]
#         return Product.objects.filter(id__in=product_ids)

#     def get_quants(self):
#         return self.cart

#     def get_qaunts(self):
#         """Backward-compatible alias for the get_quants() typo."""
#         return self.get_quants()

#     def __len__(self):
#         return sum(int(qty) for qty in self.cart.values())

#     def __iter__(self):
#         products = self.get_prods()
#         product_map = {str(p.id): p for p in products}

#         for pid, qty in self.cart.items():
#             product = product_map.get(pid)
#             if not product:
#                 continue
#             quantity = int(qty)
#             yield {
#                 "product": product,
#                 "quantity": quantity,
#                 "price": product.price,
#                 "total_price": product.price * quantity,
#             }

#     def cart_total(self):
#         return sum(item["total_price"] for item in self)

