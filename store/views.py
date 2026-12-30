import ast
import json

from cart.cart import Cart
from django import forms
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout, update_session_auth_hash
from django.contrib.auth.models import User
from django.db.models import Q
from django.shortcuts import redirect, render
from payment.forms import ShippingForm
from payment.models import ShippingAddress

from .forms import ChangePasswordForm, SignUpForm, UpdateUserForm
from .models import Category, Product, Profile


def search(request):
    query = request.GET.get("searched", "").strip()
    results = Product.objects.none()

    if query:
        results = Product.objects.filter(
            Q(name__icontains=query) | Q(description__icontains=query)
        )

    return render(
        request,
        "search.html",
        {"searched": query, "results": results},
    )


def update_info(request):
    if not request.user.is_authenticated:
        messages.error(request, "You must be logged in to update your account")
        return redirect("home")

    current_user = request.user
    shipping_user = ShippingAddress.objects.filter(user=current_user).first()

    form = UpdateUserForm(request.POST or None, instance=current_user)
    shipping_form = ShippingForm(request.POST or None, instance=shipping_user)

    if request.method == "POST":
        if form.is_valid() or shipping_form.is_valid():
            form.save()
            shipping = shipping_form.save(commit=False)
            shipping.user = current_user
            shipping.save()
            update_session_auth_hash(request, current_user)
            messages.success(request, "Your Info has been Updated")
            return redirect("update_info")
        messages.error(request, "Please correct the errors below.")

    return render(
        request,
        "update_info.html",
        {"form": form, "shipping_form": shipping_form},
    )


def update_password(request):
    if not request.user.is_authenticated:
        messages.error(request, "You must be logged in to update your password.")
        return redirect("home")

    current_user = request.user
    if request.method == "POST":
        form = ChangePasswordForm(current_user, request.POST)
        if form.is_valid():
            form.save()
            update_session_auth_hash(request, current_user)
            messages.success(request, "Your password has been updated successfully.")
            return redirect("update_user")
        for error in list(form.errors.values()):
            messages.error(request, error)
    else:
        form = ChangePasswordForm(current_user)

    return render(request, "update_password.html", {"form": form})


def update_user(request):
    if not request.user.is_authenticated:
        messages.error(request, "You must be logged in to update your account")
        return redirect("home")

    current_user = request.user
    user_form = UpdateUserForm(request.POST or None, instance=current_user)

    if request.method == "POST" and user_form.is_valid():
        user_form.save()
        update_session_auth_hash(request, current_user)
        messages.success(request, "Your Account has been Updated")
        return redirect("home")

    return render(request, "update_user.html", {"form": user_form})


def category_summary(request):
    categories = Category.objects.all()
    return render(request, "category_summary.html", {"categories": categories})


def category(request, foo):
    foo = foo.replace("-", " ")
    try:
        category_obj = Category.objects.get(name=foo)
        products = Product.objects.filter(category=category_obj)
        return render(
            request,
            "category.html",
            {"products": products, "category": category_obj},
        )
    except Category.DoesNotExist:
        messages.error(request, "No such category found")
        return redirect("home")


def product(request, pk):
    product_obj = Product.objects.get(id=pk)
    return render(request, "product.html", {"product": product_obj})


def home(request):
    products = Product.objects.all()
    return render(request, "home.html", {"products": products})


def about(request):
    return render(request, "about.html", {})


def login_user(request):
    if request.method == "POST":
        username = request.POST["username"]
        password = request.POST["password"]
        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)

            profile = Profile.objects.filter(user=user).first()
            saved_cart = profile.old_cart if profile else ""

            if saved_cart:
                try:
                    converted_cart = json.loads(saved_cart)
                except (json.JSONDecodeError, TypeError):
                    try:
                        converted_cart = ast.literal_eval(saved_cart)
                    except (ValueError, SyntaxError):
                        converted_cart = {}

                if isinstance(converted_cart, dict):
                    cart = Cart(request)
                    product_ids = [int(k) for k in converted_cart.keys()]
                    products = Product.objects.in_bulk(product_ids)

                    for key, value in converted_cart.items():
                        product_obj = products.get(int(key))
                        if product_obj:
                            qty = (
                                value.get("qty", value)
                                if isinstance(value, dict)
                                else value
                            )
                            cart.add(product=product_obj, quantity=int(qty))

            messages.success(request, "You have been logged in")
            return redirect("home")

        messages.error(request, "There was an error, please try again")
        return redirect("login")

    return render(request, "login.html", {})


def logout_user(request):
    logout(request)
    messages.success(request, "You have been logged out... thanks for checking in")
    return redirect("home")


def register_user(request):
    if request.method == "POST":
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "You have successfully registered")
            return redirect("home")
        messages.error(request, "Registration Unsuccessful. Invalid information.")
        return redirect("register")

    form = SignUpForm()
    return render(request, "register.html", {"form": form})


# from django.shortcuts import render
# from .models import Product,Category,Profile
# from django.contrib import messages
# from django.contrib.auth import authenticate,login,logout
# from django.shortcuts import redirect
# from django.contrib.auth.models import User
# from django.contrib.auth.forms import UserCreationForm
# from django import forms
# from payment.forms import ShippingForm
# from payment.models import ShippingAddress
# from .forms import SignUpForm,UpdateUserForm,ChangePasswordForm
# from django.contrib.auth import update_session_auth_hash
# from django.db.models import Q
# import json
# from cart.cart import Cart
# from store.models import Profile

# # Create your views here.
# # def search(request):
# #     #Determine if they filled out the form
# #     if request.method == "POST":
# #         searched = request.POST['searched']
# #         #Query the database for products that match the search term
# #         searched = Product.objects.filter(name__icontains=searched) 
# #         return render(request,'search.html',{'searched':searched})
# #     else:
# #         return render(request,'search.html',{})

# def search(request):
#     query = request.GET.get("searched", "").strip()
#     results = Product.objects.none()

#     if query:
#         results = Product.objects.filter(
#             Q(name__icontains=query) | Q(description__icontains=query)
#         )

#     return render(
#         request,
#         "search.html",
#         {"searched": query, "results": results},
#     )


# def update_info(request):
#     if request.user.is_authenticated:
#         #Get current user
#         current_user = User.objects.get(id=request.user.id)
#         #Get current user's info
#         shipping_user = ShippingAddress.objects.get(id=request.user.id)
#         #Get Original User Form

#         form = UpdateUserForm(request.POST or None, instance=current_user)
#         #Get User Shipping form
#         # shipping_form = ShippingForm(request.POST or None , instance=shipping_user)
#         shipping_user = ShippingAddress.objects.filter(user=request.user).first()
#         shipping_form = ShippingForm(request.POST or None, instance=shipping_user)

#         if form.is_valid():
#             form.save()
#             login(request,current_user)
#             messages.success(request,("Your Info has been Updated"))
#             return redirect('home')
#         # return render(request, 'update_info.html', {'form': form})
#         return render(request,"update_info.html",{"user_form": user_form,"shipping_form": shipping_form,},)
#     else:
#         messages.success(request,("You must be logged in to update your account"))
#         return redirect('home')
#     return render(request,"update_info.html",{"user_form": user_form,"shipping_form": shipping_form,},)



# def update_password(request):
#     if request.user.is_authenticated:
#         current_user = request.user
#         if request.method == 'POST':
#             form = ChangePasswordForm(current_user, request.POST)
#             if form.is_valid():
#                 form.save()
#                 messages.success(request, "Your password has been updated successfully.")

#                 # login(request, current_user)  # Log the user in with the new password
#                 return redirect('update_user')  # Redirect to the update_user page after successful password change
#             else:
#                 for error in list(form.errors.values()):
#                     messages.error(request, error)

#                 # update_session_auth_hash(request, form.user)  # Important!
#         else:
#             form = ChangePasswordForm(current_user)
#         return render(request, "update_password.html", {"form": form})
#     else:
#         messages.error(request, "You must be logged in to update your password.")
#         return redirect('home')


# def update_user(request):
#     if request.user.is_authenticated:
#         current_user = User.objects.get(id=request.user.id)
#         user_form = UpdateUserForm(request.POST or None, instance=current_user)
    
#         if user_form.is_valid():
#             user_form.save()
#             login(request,current_user)
#             messages.success(request,("Your Account has been Updated"))
#             return redirect('home')
#         return render(request, 'update_user.html', {'form': user_form})
#     else:
#         messages.success(request,("You must be logged in to update your account"))
#         return redirect('home')
#     return render(request, 'update_user.html', {})


# def category_summary(request):
#     categories = Category.objects.all()
#     return render(request, 'category_summary.html', {'categories': categories})


# def category(request,foo):
#     # Replace Hyphens with spaces in the category name
#     foo = foo.replace('-',' ')
#     #Grab the category from the url
#     try:
#         #Let's look up the category
#         category = Category.objects.get(name=foo)
#         products = Product.objects.filter(category=category)
#         return render(request,'category.html',{'products':products,'category':category})
#     except:
#         messages.success(request,("No such category found"))
#         return redirect('home')
    


# def product(request,pk):
#     product = Product.objects.get(id=pk)
#     return render(request,'product.html',{'product':product})


# def home(request):
#     products = Product.objects.all()
#     return render(request,'home.html',{'products':products})

# def about(request):
#     return render(request,'about.html',{})



# def login_user(request):
#     if request.method == "POST":
#         username = request.POST['username']
#         password = request.POST['password']
#         user = authenticate(request,username=username,password=password)
#         if user is not None:
#             login(request,user)

#             # Do some shopping cart Stuff
#             current_user = Profile.objects.get(user__id=request.user.id)
#             # Get their saved cart from database
#             saved_cart = current_user.old_cart
#             #Convert database string to python dictionary
#             if saved_cart:
#                 #Convert to Dictionary using JSON
#                 converted_cart = json.loads(saved_cart)
#                 # Add the loaded Dictionary to our session
#                 # Get the Cart
#                 cart = Cart(request)
#                 #Loop thru the cart and add the items from the database
#                 for key,value in converted_cart.items():
#                     cart.db_add(product=key,quantity=value)

#             messages.success(request,("You have been logged in"))
#             return redirect('home')
#         else:
#             messages.success(request,("There was an error,please try again"))
#             return redirect('login')
#     else:
#         return render(request,'login.html',{})

# def logout_user(request):
#     logout(request)
#     messages.success(request,("You have been logged out... thanks for checking in"))
#     return redirect('home')


# def register_user(request):
#     form = SignUpForm()
#     if request.method == "POST":
#         form = SignUpForm(request.POST)
#         if form.is_valid():
#             form.save()
#             # Authenticate and login
#             username = form.cleaned_data['username']
#             password = form.cleaned_data['password1']
#             user = authenticate(username=username,password=password)
#             login(request,user)
#             messages.success(request,("You have successfully registered"))
#             return redirect('home')
#         else:
#             messages.success(request,("Registration Unsuccessful. Invalid information."))
#             return redirect('register')
#     else:
    
#         return render(request,'register.html',{'form':form,})