from django.shortcuts import render
from django.shortcuts import get_object_or_404, redirect
from cart.models import Cartpost 
#replace above with jobpost model

def add(request, id):
    get_object_or_404(Cartpost, id=id)
    cart = request.session.get('cart', {})
    cart[str(id)] = id
    request.session['cart'] = cart
    return redirect('home.index')

def remove(request, id):
    get_object_or_404(Cartpost, id=id)
    cart = request.session.get('cart', {})
    print(cart)
    if cart:
        cart.pop(str(id))
    request.session['cart'] = cart
    return redirect('cart.index')

def more(request, id):
    return redirect('cart.index')

# add to cart button needs to be added to jobpost template

        # <p class="card-text">
        #   <form method="post"
        #     action="{% url 'cart.add'
        #     id=template_data.movie.id %}">
        #     <div class="row">
        #       {% csrf_token %}
        #       <div class="col-auto">
        #         <div class="input-group col-auto">
        #           <div class="input-group-text">Quantity
        #             </div>
        #           <input type="number" min="1" max="10"
        #             class="form-control quantity-input"
        #             name="quantity" value="1">
        #         </div>
        #       </div>
        #       <div class="col-auto">
        #         <button class="btn bg-dark text-white"
        #           type="submit">Add to cart</button>
        #       </div>
        #     </div>
        #   </form>
        # </p>
def index(request):
    cart = list((request.session.get('cart', {1:1,2:2})).values())
    if len(cart) == 0:
        request.session['cart'] = {1:1,2:2,3:3}
        cart = [1,2,3]
    posts_in_cart = Cartpost.objects.filter(id__in=cart)
        #cart_total = calculate_cart_total(cart,movies_in_cart)
    template_data = {}
    template_data['title'] = 'Opportunities'
    template_data['posts_in_cart'] = posts_in_cart
    #template_data['cart_total'] = cart_total
    return render(request, 'cart/index.html',
        {'template_data': template_data})