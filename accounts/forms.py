from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.forms import UserChangeForm
from .models import CustomUser

# Custom registration form that extends Django's built-in UserCreationForm
class RegisterForm(UserCreationForm):
    # Adding email and phone fields to the registration form
    email = forms.EmailField(required=True)
    phone = forms.CharField(max_length=20, required=False)

    class Meta:
        # Specify the custom user model and the fields to include in the form
        model = CustomUser
        fields = ['username', 'email', 'phone', 'password1', 'password2']

    def save(self, commit=True):
        # Overriding the save method to set the email and phone fields on the user instance
        user = super().save(commit=False)
        user.email = self.cleaned_data['email'] # Set the email field from the cleaned data
        user.phone = self.cleaned_data.get('phone', '') # Set the phone field if provided, otherwise default to an empty string
        user.role = 'attendee'
        if commit:
            user.save()
        return user


# Form for users to update their profile information
class ProfileUpdateForm(UserChangeForm):
    password = None  # hides the password field that UserChangeForm includes by default
    role = None  # hides the role field that UserChangeForm includes by default
    class Meta:
        model = CustomUser
        fields = ['username', 'email', 'phone', 'first_name', 'last_name']
