from django.shortcuts import render, redirect
from django.urls import reverse_lazy
from django.contrib.auth.views import LoginView, PasswordResetView, PasswordChangeView
from django.contrib import messages
from django.contrib.messages.views import SuccessMessageMixin
from django.views import View
from django.contrib.auth.decorators import login_required 
from django.contrib.auth import logout as auth_logout
from .forms import RegisterForm, LoginForm, UpdateUserForm, UpdateProfileForm
import base64
from io import BytesIO
from django.http import JsonResponse


def home(request):
    return render(request, 'users/home.html')

@login_required(login_url='users-register')


def index(request):
    return render(request, 'app/index.html')

class RegisterView(View):
    form_class = RegisterForm
    initial = {'key': 'value'}
    template_name = 'users/register.html'

    def dispatch(self, request, *args, **kwargs):
        # will redirect to the home page if a user tries to access the register page while logged in
        if request.user.is_authenticated:
            return redirect(to='/')

        # else process dispatch as it otherwise normally would
        return super(RegisterView, self).dispatch(request, *args, **kwargs)

    def get(self, request, *args, **kwargs):
        form = self.form_class(initial=self.initial)
        return render(request, self.template_name, {'form': form})

    def post(self, request, *args, **kwargs):
        form = self.form_class(request.POST)

        if form.is_valid():
            form.save()

            username = form.cleaned_data.get('username')
            messages.success(request, f'Account created for {username}')

            return redirect(to='login')

        return render(request, self.template_name, {'form': form})


# Class based view that extends from the built in login view to add a remember me functionality

class CustomLoginView(LoginView):
    form_class = LoginForm

    def form_valid(self, form):
        remember_me = form.cleaned_data.get('remember_me')

        if not remember_me:
            # set session expiry to 0 seconds. So it will automatically close the session after the browser is closed.
            self.request.session.set_expiry(0)

            # Set session as modified to force data updates/cookie to be saved.
            self.request.session.modified = True

        # else browser session will be as long as the session cookie time "SESSION_COOKIE_AGE" defined in settings.py
        return super(CustomLoginView, self).form_valid(form)


class ResetPasswordView(SuccessMessageMixin, PasswordResetView):
    template_name = 'users/password_reset.html'
    email_template_name = 'users/password_reset_email.html'
    subject_template_name = 'users/password_reset_subject'
    success_message = "We've emailed you instructions for setting your password, " \
                      "if an account exists with the email you entered. You should receive them shortly." \
                      " If you don't receive an email, " \
                      "please make sure you've entered the address you registered with, and check your spam folder."
    success_url = reverse_lazy('users-home')


class ChangePasswordView(SuccessMessageMixin, PasswordChangeView):
    template_name = 'users/change_password.html'
    success_message = "Successfully Changed Your Password"
    success_url = reverse_lazy('users-home')

from .models import Profile

def profile(request):
    user = request.user
    # Ensure the user has a profile
    if not hasattr(user, 'profile'):
        Profile.objects.create(user=user)
    
    if request.method == 'POST':
        user_form = UpdateUserForm(request.POST, instance=request.user)
        profile_form = UpdateProfileForm(request.POST, request.FILES, instance=request.user.profile)

        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()
            messages.success(request, 'Your profile is updated successfully')
            return redirect(to='users-profile')
    else:
        user_form = UpdateUserForm(instance=request.user)
        profile_form = UpdateProfileForm(instance=request.user.profile)

    return render(request, 'users/profile.html', {'user_form': user_form, 'profile_form': profile_form})



import os
import requests
from django.shortcuts import render
from .models import Prediction, Prediction1

# Global cache for tokenizer and models
_url_tokenizer = None
_url_model = None
_text_tokenizer = None
_text_model = None

_loaded_local_url = False
_loaded_local_text = False

def load_local_models():
    global _url_tokenizer, _url_model, _text_tokenizer, _text_model
    global _loaded_local_url, _loaded_local_text

    # Skip loading local models if we are running in Vercel to save memory/avoid crashes
    if os.environ.get("VERCEL"):
        return

    try:
        from transformers import BertTokenizer, BertForSequenceClassification
        import torch

        # Load URL classification model
        if not _loaded_local_url:
            try:
                _url_tokenizer = BertTokenizer.from_pretrained('bert-base-uncased')
                # Try both root and App subdirectory for compatibility
                model_path = 'App/saved_url_model' if os.path.exists('App/saved_url_model') else 'saved_url_model'
                if os.path.exists(model_path):
                    _url_model = BertForSequenceClassification.from_pretrained(model_path)
                    _url_model.eval()
                    _loaded_local_url = True
                    print("Local URL classification model loaded successfully.")
                else:
                    print(f"Local URL model folder not found at {model_path}.")
            except Exception as e:
                print(f"Failed to load local URL model: {e}")

        # Load Text classification model
        if not _loaded_local_text:
            try:
                _text_tokenizer = BertTokenizer.from_pretrained('bert-base-uncased')
                model_path = 'App/saved_text_model' if os.path.exists('App/saved_text_model') else 'saved_text_model'
                if os.path.exists(model_path):
                    _text_model = BertForSequenceClassification.from_pretrained(model_path)
                    _text_model.eval()
                    _loaded_local_text = True
                    print("Local text classification model loaded successfully.")
                else:
                    print(f"Local text model folder not found at {model_path}.")
            except Exception as e:
                print(f"Failed to load local text model: {e}")
    except ImportError:
        print("transformers or torch not installed. Running in serverless/API-only mode.")

# Initial try to load local models
load_local_models()

def query_huggingface_api(text, model_id):
    """
    Sends a query to the Hugging Face Inference API.
    """
    try:
        api_url = f"https://api-inference.huggingface.co/models/{model_id}"
        headers = {}
        # Support token authentication if configured in environment variables
        hf_token = os.environ.get("HF_API_KEY")
        if hf_token:
            headers["Authorization"] = f"Bearer {hf_token}"
            
        response = requests.post(api_url, headers=headers, json={"inputs": text}, timeout=8)
        if response.status_code == 200:
            res = response.json()
            # Standard sequence classification API returns [[{"label": "...", "score": ...}, ...]]
            if isinstance(res, list) and len(res) > 0:
                predictions = res[0]
                if isinstance(predictions, list) and len(predictions) > 0:
                    best_match = max(predictions, key=lambda x: x.get("score", 0))
                    return best_match.get("label", "").lower()
            elif isinstance(res, dict) and "error" in res:
                print(f"Hugging Face API returned error: {res['error']}")
        else:
            print(f"Hugging Face API responded with status {response.status_code}: {response.text}")
    except Exception as e:
        print(f"Hugging Face API exception: {e}")
    return None

def predict_url(text):
    # Try local BERT URL model first
    if _loaded_local_url:
        try:
            import torch
            inputs = _url_tokenizer(text, return_tensors="pt", truncation=True, padding=True, max_length=128)
            with torch.no_grad():
                outputs = _url_model(**inputs)
            predicted_class_id = torch.argmax(outputs.logits, dim=1).item()
            label_map = {
                0: "benign",
                1: "defacement",
                2: "malware",
                3: "phishing"
            }
            return label_map.get(predicted_class_id, "benign")
        except Exception as e:
            print(f"Error running local URL model: {e}")

    # Fallback 1: Query Hugging Face Inference API
    # Using 'r3ddkahili/final-complete-malicious-url-model' (benign, defacement, malware, phishing)
    hf_label = query_huggingface_api(text, "r3ddkahili/final-complete-malicious-url-model")
    if hf_label:
        # Check standard labels
        mapping = {
            "label_0": "benign",
            "label_1": "defacement",
            "label_2": "malware",
            "label_3": "phishing"
        }
        for k, v in mapping.items():
            if k in hf_label:
                return v
        for v in mapping.values():
            if v in hf_label:
                return v
        return hf_label

    # Fallback 2: Basic Heuristics (no network dependencies)
    low_text = text.lower()
    if any(kw in low_text for kw in ["login", "signin", "verify", "secure", "bank", "account", "update", "paypal"]):
        return "phishing"
    if any(kw in low_text for kw in [".exe", ".zip", ".scr", ".rar", "download"]):
        return "malware"
    if any(kw in low_text for kw in ["index.php", "wp-content", "admin"]):
        return "defacement"
    return "benign"

def predict_text(text):
    # Try local BERT Text model first
    if _loaded_local_text:
        try:
            import torch
            inputs = _text_tokenizer(text, return_tensors="pt", truncation=True, padding=True, max_length=128)
            with torch.no_grad():
                outputs = _text_model(**inputs)
            predicted_class_id = torch.argmax(outputs.logits, dim=1).item()
            label_map = {
                0: "ham",
                1: "spam"
            }
            return label_map.get(predicted_class_id, "ham")
        except Exception as e:
            print(f"Error running local text model: {e}")

    # Fallback 1: Query Hugging Face Inference API
    # Using 'mrm8488/bert-tiny-finetuned-sms-spam-detection'
    hf_label = query_huggingface_api(text, "mrm8488/bert-tiny-finetuned-sms-spam-detection")
    if hf_label:
        mapping = {
            "label_0": "ham",
            "label_1": "spam"
        }
        for k, v in mapping.items():
            if k in hf_label:
                return v
        for v in mapping.values():
            if v in hf_label:
                return v
        return hf_label

    # Fallback 2: Basic Heuristics
    low_text = text.lower()
    if any(kw in low_text for kw in ["win", "prize", "cash", "urgent", "claim", "free", "award", "gift", "offer"]):
        return "spam"
    return "ham"

def Deploy(request): 
    if request.method == "POST":
        int_features = [x for x in request.POST.values()]
        input_text2 = int_features[1:]
        print(input_text2)

        if isinstance(input_text2[0], str):
            result = input_text2[0]
        else:
            result = None

        print(result)

        predicted_class = predict_url(result)
        print(f"Predicted URL Label: {predicted_class}")

        Prediction.objects.create(input_text=result, output_label=predicted_class)
        
        return render(request, 'app/output.html', {"prediction_text":predicted_class})
    else:
        return render (request, 'app/Deploy.html')

def Deploy1(request): 
    if request.method == "POST":
        int_features = [x for x in request.POST.values()]
        input_text2 = int_features[1:]
        print(input_text2)

        if isinstance(input_text2[0], str):
            result = input_text2[0]
        else:
            result = None

        print(result)

        predicted_class = predict_text(result)
        print(f"Predicted Text Label: {predicted_class}")

        Prediction1.objects.create(input_text=result, output_label=predicted_class)
        
        return render(request, 'app/output1.html', {"prediction_text":predicted_class})
    else:
        return render (request, 'app/Deploy1.html')
       

def database(request):
    recent_predictions = Prediction.objects.all() # Get the 10 most recent predictions
    return render(request, 'app/database.html', {"recent_predictions": recent_predictions})

def database1(request):
    recent_predictions = Prediction1.objects.all().order_by('-created_at')[:50]  # Get the 10 most recent predictions
    return render(request, 'app/database1.html', {"recent_predictions": recent_predictions})




def report(request):
    return render(request, 'app/report.html')

def report1(request):
    return render(request, 'app/report1.html')



def logout_view(request):  
    auth_logout(request)
    return redirect('/')


from .models import Profile

def profile_list(request):
   recent_predictions = Profile.objects.all()
 
   return render(request,'app/profile_list.html',{'profiles':   recent_predictions })
