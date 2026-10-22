from django.shortcuts import render
from django.shortcuts import get_object_or_404, redirect
from recruiters.models import Job
from django.contrib.auth.decorators import login_required

@login_required
def add(request, id):
    job = get_object_or_404(Job, id=id, status=Job.Status.APPROVED)
    cart = request.session.get('cart', [])
    if job.id not in cart:
        cart.append(job.id)
    request.session['cart'] = cart
    return redirect('cart.index')

@login_required
def remove(request, id):
    cart = request.session.get('cart', [])
    if id in cart:
        cart.remove(id)
    request.session['cart'] = cart
    return redirect('cart.index')

def more(request, id):
    return redirect('cart.index')

@login_required
def index(request):
    ids = request.session.get('cart', [])
    jobs = Job.objects.filter(id__in=ids).select_related('recruiter')
    return render(request, 'cart/index.html', {
        'template_data': {'title': 'Your Opportunities', 'posts_in_cart': jobs},
    })