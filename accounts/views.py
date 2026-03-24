from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import PasswordChangeForm
from django.contrib.auth import update_session_auth_hash
from django.contrib import messages
from .forms import RegisterForm, ProfileUpdateForm
from .models import CustomUser


def register_view(request):
    # If the user is already authenticated, redirect them to the event list page
    if request.user.is_authenticated:
        return redirect('event_list')
    # Handle POST request when the registration form is submitted
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)  # Log the user in immediately after registration
            messages.success(request, f'Welcome, {user.username}! Your account has been created.')
            return redirect('event_list')
    else:
        form = RegisterForm()
    return render(request, 'accounts/register.html', {'form': form})


@login_required
# View for users to update their profile information
def profile_view(request):
    # Initialize the profile update form and password change form with the current user's information
    profile_form = ProfileUpdateForm(instance=request.user)
    password_form = PasswordChangeForm(user=request.user)

    if request.method == 'POST':
        # Determine which form was submitted based on the name of the submit button
        if 'update_profile' in request.POST:
            # Process profile update form
            profile_form = ProfileUpdateForm(request.POST, instance=request.user)
            if profile_form.is_valid():
                profile_form.save()
                messages.success(request, 'Profile updated successfully!')
                return redirect('profile')

        elif 'change_password' in request.POST:
            # Process password change form
            password_form = PasswordChangeForm(user=request.user, data=request.POST)
            if password_form.is_valid():
                password_form.save()
                # Keeps the user logged in after password change
                update_session_auth_hash(request, password_form.user)
                messages.success(request, 'Password changed successfully!')
                return redirect('profile')

    return render(request, 'accounts/profile.html', {
        'profile_form': profile_form,
        'password_form': password_form,
    })


@login_required
def manage_users(request):
    # Admin-only: list and manage all users
    if not request.user.is_admin_user():
        messages.error(request, 'Access denied.')
        return redirect('event_list')
    users = CustomUser.objects.all().order_by('-date_joined')
    return render(request, 'accounts/manage_users.html', {'users': users})


@login_required
def delete_user(request, user_id):
    # Admin-only: delete a user
    if not request.user.is_admin_user():
        messages.error(request, 'Access denied.')
        return redirect('event_list')
    user = get_object_or_404(CustomUser, pk=user_id)
    # Prevent admins from deleting their own account through this interface
    if user == request.user:
        messages.error(request, "You cannot delete your own account here.")
        return redirect('manage_users')
    # Confirm deletion with a POST request to prevent accidental deletions via GET requests
    if request.method == 'POST':
        username = user.username
        user.delete()
        messages.success(request, f'User "{username}" has been deleted.')
        return redirect('manage_users')
    return render(request, 'accounts/confirm_delete_user.html', {'target_user': user})
