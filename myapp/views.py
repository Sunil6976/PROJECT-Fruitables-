from email.policy import default
from inspect import signature
from unicodedata import category
from django.shortcuts import render,redirect
from django.contrib.auth.models import User
from django.contrib.auth import login,logout,authenticate
from django.contrib.auth.decorators import login_required
from myapp.models import *
from django.http import HttpResponse,JsonResponse
from django.views.decorators.csrf import csrf_exempt
import razorpay
from django.core.mail import send_mail
from django.conf import settings
from django.db import transaction


# Create your views here.
def register(request):
    if request.method=="POST":
        f_name=request.POST.get('f_name')
        l_name=request.POST.get('l_name')
        email=request.POST.get('email')
        username=request.POST.get('username')
        password=request.POST.get('password')
        if User.objects.filter(username=username).exists():
            return render(request,'register.html',{'err':'Username Already Exists!!'})
        elif User.objects.filter(email=email).exists():
            return render(request,'register.html',{'err':'Email Already Exists!!'})
        else:
            user=User(first_name=f_name,last_name=l_name,email=email,username=username)
            user.set_password(password)
            user.save()
            RegisterInfo.objects.create(user=user)
            login(request,user)
            return redirect('index')
            # return render(request,'register.html',{'msg':'Registration Successfully!!'})
    return render(request,'register.html')






def login_user(request):
    if request.method=="POST":
        username=request.POST.get('username')
        password=request.POST.get('password')
        a=authenticate(username=username,password=password)
        if a is None:
            return render(request,'login.html',{'error':'Invalid Credential'})
        else:
            login(request,a)
            LoginInfo.objects.create(user=a)
            return redirect('index')
    return render(request,'login.html')





@login_required(login_url='login')
def logout_user(request):
    logout(request)
    return redirect('index')


        
        
def index(request):
    categories=Category.objects.all()
    products=Products.objects.all()
    return render(request,'index.html',{'categories':categories,'products':products})




def shop(request):
    return  render(request,'shop.html')



def shop_detail(request):
    return render(request,'shop-detail.html')



@login_required(login_url='login')
def cart(request):
    cart=AddtoCart.objects.filter(user=request.user)
    sum=0
    for c in cart:
        sum+=c.total_price()
    return render(request,'cart.html',{'cart':cart,"subtotal":sum})



def addtocart(request):
    # 1️⃣ URL se product id uthao
    # 2️⃣ Product ka data lao
    # 3️⃣ Check karo user login hai ya nahi
    # 4️⃣ Agar login nahi → error / login message
    # 5️⃣ Agar login hai:
    #       ✔️ Cart me product already hai?
    #             ➝ qty +1
    #       ❌ Nahi hai?
    #             ➝ naya product add karo
    pid=request.GET.get('pid')
    product=Products.objects.get(pk=pid)
    user=request.user
    if user.is_anonymous:
        return HttpResponse(user)
    else:
        # cart=AddtoCart.objects.filter(user=user,product=product).first()
        # if (len(isexist)>=1):
        #     isexist[0].Qty = isexist[0].Qty+1
        #     isexist[0].save()
        # else:
        #     AddtoCart.objects.create(user=user,product=product,Qty=1)
        #     return JsonResponse({'status':'success',"qty":isexist.Qty})
        cart = AddtoCart.objects.filter(user=user, product=product).first()
        if cart:
            cart.Qty += 1
            cart.save()
        else:
            cart = AddtoCart.objects.create(
            user=user,
            product=product,
            Qty=1)
        return JsonResponse({'status': 'success', 'qty': cart.Qty})



def changeqty(request):
    pid = request.GET.get('pid')
    action = request.GET.get('action')

    cart = AddtoCart.objects.get(
        user=request.user,
        product_id=pid
    )

    if action == 'plus':
        if cart.Qty<cart.product.qty:
            cart.Qty += 1
            cart.save()
        else:
            return JsonResponse({'status':'max'})

    elif action == 'minus':
        if cart.Qty > 1:
            cart.Qty -= 1
        else:
            cart.delete()
            return JsonResponse({'status': 'removed' ,'pid':pid})

    cart.save()
    return JsonResponse({'status': 'success', 'qty': cart.Qty})



def deletecart(request):
    pid=request.GET.get('pid')
    cart=AddtoCart.objects.get(product_id=pid,user=request.user)
    cart.delete()
    return JsonResponse({'status':'success'})


@login_required(login_url='login')
def checkout(request):
    cart=AddtoCart.objects.filter(user=request.user)
    sum=0
    discount=0
    for c in cart:
        sum+=c.total_price()
    total=sum-discount
    return render(request,'chackout.html',{'cart':cart,"subtotal":sum,"total":int(total)})




def testimonial(request):
    return render(request,'testimonial.html')



def error_404(request):
    return render(request,'404.html')



def contact(request):
    return render(request,'contact.html')


def getcategories(request):
    categories=Category.objects.all()
    return JsonResponse({'categories':list(categories.values())})



def getproducts(request):
    user = request.user
    catid = request.GET.get('catid', 0)

    # 🔹 products filter
    if int(catid) > 0:
        products = Products.objects.filter(category_id=catid)
        
    else:
        products = Products.objects.all()

    data = []

    for p in products:
        item = {
            'id': p.id,
            'name': p.name,
            'price': p.price,
            'image': str(p.image),
            'stock_qty': p.qty,
            'in_cart': False,   # ✅ default
            'qty': 0, 
        }

        if user.is_authenticated:
            cart = AddtoCart.objects.filter(user=user, product=p).first()
            if cart:
                item['in_cart'] = True
                item['qty'] = cart.Qty

        # ✅ हर product add होगा
        data.append(item)

    # ✅ loop के बाहर return
    return JsonResponse({'products': data})


def search_product(request):

    value = request.GET.get("value")
    user = request.user

    products = Products.objects.filter(name__startswith=value)

    product_list = []

    for p in products:

        cart_item = None

        if user.is_authenticated:
            cart_item = AddtoCart.objects.filter(user=user, product=p).first()

        product_list.append({
            "id": p.id,
            "name": p.name,
            "price": p.price,
            "image": str(p.image),
            "category_name": p.category.name,
            "in_cart": cart_item is not None,
            "qty": cart_item.Qty if cart_item else 0,
            "stock_qty": p.qty
        })

    return JsonResponse({'products': product_list})





    

  

def payment_function(request):
    amt=int(request.GET.get('amt'))
    client = razorpay.Client(auth=("rzp_test_S9di9WKIsbeZKe", "eGGEuhyKkZ7LJIEAPRKUnynO"))
    data = { "amount": amt*100, "currency": "INR", "receipt": "order_rcptid_11" }
    payment = client.order.create(data=data) 
    return JsonResponse(payment)

# @csrf_exempt
# def save_response(request):
#     if request.method=="POST":
#         user=request.user
#         payment_id=request.POST.get('payment_id')
#         order_id=request.POST.get('order_id')
#         signature=request.POST.get('signature')
#         amount=request.POST.get('amount')

#         PaymentData.objects.create(user=user,
#         razerpay_payment_id=order_id,
#         razerpay_order_id=payment_id,
#         razerpay_signature=signature,
#         amount=amount)
#         return JsonResponse({"status": "saved"})


@login_required(login_url='login')
def account(request):
    user=request.user
    order=Order.objects.filter(user=user)
    return render(request,'account.html',{"order":order})

def address(request):
    address_id=request.GET.get('address_id')
    if request.method=='POST':
        user=request.user
        first_name=request.POST.get('first_name')
        last_name=request.POST.get('last_name')
        company_name=request.POST.get('company_name')
        address=request.POST.get('address')
        town=request.POST.get('town')
        state=request.POST.get('state')
        country=request.POST.get('country')
        postcode=request.POST.get('postcode')
        email=request.POST.get('email')
        mobile=request.POST.get('mobile')
        order_note=request.POST.get('text')

        if address_id:
            cust_addr=Address.objects.get(pk=address_id,user=user)
            cust_addr.first_name=first_name
            cust_addr.last_name=last_name
            cust_addr.company_name=company_name
            cust_addr.address=address
            cust_addr.town=town
            cust_addr.state=state
            cust_addr.country=country
            cust_addr.postcode=postcode
            cust_addr.email=email
            cust_addr.mobile=mobile
            cust_addr.order_note=order_note
            cust_addr.save()
            return redirect(request,'payment.html')
        else:
            addr=Address.objects.create(user=user,first_name=first_name,last_name=last_name,company_name=company_name,address=address,town=town,state=state,
                               country=country,postcode=postcode,email=email,mobile=mobile,order_note=order_note)
        return JsonResponse({'status':'success',"address_id":addr.id})
    
def get_address(request):
    address=Address.objects.filter(user=request.user)
    return JsonResponse({'address':list(address.values())})



@transaction.atomic
def make_order(request):
    user = request.user

    pay_id = request.GET.get('pay_id')
    order_id = request.GET.get('order_id')
    receipt_no = request.GET.get('signature')
    amount = request.GET.get('amount')
    address_id = request.GET.get('address_id')

    address = Address.objects.get(pk=address_id)
    cart = AddtoCart.objects.filter(user=user)

    #  STEP 1: Stock check (pehle sirf validate)
    for c in cart:
        if c.product.qty < c.Qty:
            return JsonResponse({'status': 'out of stock'})

    #  STEP 2: Order create
    order = Order.objects.create(
        user=user,
        pay_id=pay_id,
        order_id=order_id,
        receipt_no=receipt_no,
        amount=amount,
        status="PAID",
        address=address
    )

    rows = ""
    count = 1

    # ✅ STEP 3: Order details + stock minus
    for c in cart:
        product = c.product

        OrderDetail.objects.create(
            user=user,
            order=order,
            product=product,
            qty=c.Qty,
            price=product.price
        )

        product.qty -= c.Qty
        product.save()

        rows += (
            f"<tr>"
            f"<td>{count}</td>"
            f"<td>{product.name}</td>"
            f"<td>₹ {product.price}</td>"
            f"<td>{c.Qty}</td>"
            f"<td>₹ {c.total_price()}</td>"
            f"</tr>"
        )

        count += 1

    # ✅ STEP 4: Cart clear
    cart.delete()

    # ✅ STEP 5: Email template
    table = f"""
<table width="100%" cellpadding="0" cellspacing="0"
       style="background:#f4f6f8;font-family:Arial,sans-serif;padding:20px;">
    <tr>
        <td align="center">
            <table width="720" cellpadding="0" cellspacing="0"
                   style="background:#ffffff;border-radius:8px;overflow:hidden;">

                <tr>
                    <td align="center"
                        style="background:#8bc34a;color:#ffffff;padding:20px;">
                        <h2 style="margin:0;">Fruitables</h2>
                        <p style="margin:5px 0 0;font-size:14px;">
                            Thank you for your order 🎉
                        </p>
                    </td>
                </tr>

                <tr>
                    <td style="padding:20px;">
                        <h3>Order Summary</h3>
                        <p><b>Order ID:</b> {order.order_id}</p>
                        <p><b>Payment ID:</b> {order.pay_id}</p>
                        <p><b>Total:</b> ₹ {order.amount}</p>
                    </td>
                </tr>

                <tr>
                    <td style="padding:20px;">
                        <h3>Products</h3>
                        <table width="100%" cellpadding="8" cellspacing="0"
                               style="border-collapse:collapse;">
                            <tr style="background:#495057;color:#ffffff;">
                                <th>ID</th>
                                <th>Product</th>
                                <th>Price</th>
                                <th>Qty</th>
                                <th>Total</th>
                            </tr>
                            {rows}
                        </table>
                    </td>
                </tr>

                <tr>
                    <td align="center"
                        style="padding:15px;font-size:12px;color:#6c757d;">
                        © 2026 Fruitables. All rights reserved.
                    </td>
                </tr>

            </table>
        </td>
    </tr>
</table>
"""

    # ✅ STEP 6: Send email
    try:
        send_mail(
            "Order Confirmation",
            "Your order has been placed successfully",
            settings.EMAIL_HOST_USER,
            [user.email],
            html_message=table
        )
    except Exception as e:
        print(e)

    return HttpResponse("Order placed successfully")


def payment(request):
    user=request.user
    address_id=request.GET.get('address_id')
    address=Address.objects.get(pk=address_id)
    cart=AddtoCart.objects.filter(user=user)
    sum=0
    for c in cart:
        sum+=c.total_price()
    return render(request,'payment.html',{'address_id':address_id,"address":address,'cart':cart,'subtotal':int(sum)})
        

def delete_all_order(request):
    user=request.user
    order=Order.objects.filter(user=user)
    order.delete()
    return HttpResponse("data deleted")


def forget_password(request):
    if request.method == "POST": 
        email=request.POST.get('email')
        try:
            user=User.objects.get(email=email)
            send_mail("password recovery",f"http://127.0.0.1:8000/setnewpass?email={email}",settings.EMAIL_HOST_USER, [email])
            return render(request,'forget_password.html',{'msg':'Recovery Link Sent To Your Registered Email'})
        except User.DoesNotExist:
            return render(request,'forget_password.html',{'err':'User Not Registered'})
    return render(request, 'forget_password.html')

    
def setnewpass(request):
    if request.method=="GET":
        email=request.GET.get('email')
    if request.method=="POST":
        email=request.POST.get('email')
        password=request.POST.get('npass')
        cpassword=request.POST.get('cpass')
        if password != cpassword:
            return render(request,'setnewpass.html',{'err':'Password Is Mismatch'})
        else:
            user=User.objects.filter(email=email).first()
            user.set_password(password)
            user.save()
            return redirect('login')
    return render(request,'setnewpass.html',{'email':email})


def edit_bill(request):
    user=request.user
    address_id=request.GET.get('address_id')
    cust_addr=Address.objects.get(pk=address_id,user=user)
    cart_item=AddtoCart.objects.filter(user=request.user)
    sum=0
    for item in cart_item:
        sum+=item.total_price()
    return render(request,'chackout.html',{'cust_addr':cust_addr,'cart_item':cart_item,'subtotal':sum})


def Product_detail(request, pid):
    product = Products.objects.get(pk=pid)
    return render(request, 'shop-detail.html', {'product': product })




def related_product(request):
    user = request.user
    pid = request.GET.get('pid')

    product = Products.objects.get(pk=pid)

    related_products = Products.objects.filter(
        category=product.category
    ).exclude(pk=product.id)

    data = []

    for p in related_products:
        item = {
            'id': p.id,
            'name': p.name,
            'price': p.price,
            'image': p.image.url if p.image else '',
            'stock_qty': p.qty,
            'category': p.category.name,
            'in_cart': False,   # ✅ same
            'qty': 0            # ✅ same
        }

        if user.is_authenticated:
            cart = AddtoCart.objects.filter(user=user, product=p).first()
            if cart:
                item['in_cart'] = True
                item['qty'] = cart.Qty

        data.append(item)

    return JsonResponse({'products': data})


# @login_required(login_url='login')
# def checkout(request):
#     c_id=request.GET.get('cid')
#     cart_data=AddtoCart.objects.filter(user=request.user)
#     sum=0
#     discount=0
#     for c in cart:
#         sum+=c.total_price()
#     total=sum-discount
#     return render(request,'chackout.html',{'cart':cart,"subtotal":sum,"total":int(total)})