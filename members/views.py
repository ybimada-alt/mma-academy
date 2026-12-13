from django.shortcuts import render, redirect
from django.contrib import messages
from .forms import MemberRegistrationForm
from .models import Club


def register(request):
    clubs = Club.objects.filter(is_active=True)
    if request.method == 'POST':
        form = MemberRegistrationForm(request.POST, request.FILES)
        if form.is_valid():
            member = form.save(commit=False)
            member.status = 'pending'
            member.save()
            messages.success(
                request,
                f"Merci {member.first_name} ! Votre demande d'inscription a été envoyée. "
                "L'administration l'examinera et vous contactera bientôt."
            )
            return redirect('register_success')
    else:
        form = MemberRegistrationForm()
    return render(request, 'members/register.html', {
        'form': form,
        'clubs': clubs,
    })


def register_success(request):
    return render(request, 'members/register_success.html')


from django.contrib.admin.views.decorators import staff_member_required
from django.http import HttpResponse, Http404
from django.shortcuts import get_object_or_404
from .models import Member, Coach
from .pdf_utils import generate_member_dossier_pdf, generate_member_badge_pdf, generate_coach_badge_pdf


@staff_member_required
def member_dossier_pdf(request, pk):
    member = get_object_or_404(Member, pk=pk)
    member.ensure_member_number()
    buf = generate_member_dossier_pdf(member)
    response = HttpResponse(buf, content_type='application/pdf')
    response['Content-Disposition'] = f'inline; filename="dossier_{member.last_name}_{member.pk}.pdf"'
    return response


@staff_member_required
def member_badge_pdf(request, pk):
    member = get_object_or_404(Member, pk=pk)
    member.ensure_member_number()
    buf = generate_member_badge_pdf(member)
    response = HttpResponse(buf, content_type='application/pdf')
    response['Content-Disposition'] = f'inline; filename="badge_{member.last_name}_{member.pk}.pdf"'
    return response


@staff_member_required
def coach_badge_pdf(request, pk):
    coach = get_object_or_404(Coach, pk=pk)
    buf = generate_coach_badge_pdf(coach)
    response = HttpResponse(buf, content_type='application/pdf')
    response['Content-Disposition'] = f'inline; filename="badge_coach_{coach.last_name}_{coach.pk}.pdf"'
    return response
