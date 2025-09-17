from django.shortcuts import render, redirect
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm, PasswordChangeForm
from django.contrib.auth import login, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.contrib import messages
import json
from .models import ChatMessage

# === User Authentication Views ===

def register_view(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('chat_page')
    else:
        form = UserCreationForm()
    return render(request, 'register.html', {'form': form})

def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('chat_page')
    else:
        form = AuthenticationForm()
    return render(request, 'login.html', {'form': form})

def logout_view(request):
    if request.method == 'POST':
        logout(request)
        return redirect('login_page')

# === Profile Views ===

@login_required
def profile_view(request):
    return render(request, 'profile.html')

@login_required
def change_password_view(request):
    if request.method == 'POST':
        form = PasswordChangeForm(request.user, request.POST)
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)  # Important to keep the user logged in
            messages.success(request, 'Your password was successfully updated!')
            return redirect('profile_page')
        else:
            messages.error(request, 'Please correct the error below.')
    else:
        form = PasswordChangeForm(request.user)
    return render(request, 'change_password.html', {'form': form})

# === Chatbot Views ===

@login_required(login_url="/login/")
def chat_view(request):
    # Load previous chat history for the logged-in user
    chat_history = ChatMessage.objects.filter(user=request.user).order_by('timestamp')
    return render(request, 'chat.html', {'chat_history': chat_history})
@login_required
def get_bot_response(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        user_input = data.get('message', '')

        # === Kisan Sahayak Bot ka Expert Dimaag (Website Data Based) ===
        KISAN_SAHAYAK_TREE = {
            # === START MENU ===
            '__start__': {
                'prompt': 'नमस्ते! मैं किसान सहायक बॉट हूँ। मैं आपकी कैसे मदद कर सकता हूँ?',
                'options': {
                    'PM-Kisan योजना (Expert)': 'menu_pm_kisan_expert',
                    'अन्य सरकारी योजनाएं': 'menu_yojana',
                    'फसल जानकारी': 'menu_fasal',
                    'पशुधन प्रबंधन': 'menu_pashudhan',
                    'मंडी और बाज़ार': 'menu_mandi',
                    'खेती की सलाह': 'menu_salah'
                }
            },
            
            # === 1. PM-Kisan Expert Menu ===
            'menu_pm_kisan_expert': {
                'prompt': '<b>PM-Kisan सम्मान निधि</b> के बारे में आप क्या जानना चाहते हैं? यह एक बहुत बड़ी योजना है।',
                'options': {
                    'योजना क्या है और फायदे?': 'answer_pm_kisan_whatis',
                    'कौन अप्लाई कर सकता है?': 'menu_eligibility',
                    'eKYC कैसे करें?': 'answer_ekyc',
                    'अपना स्टेटस कैसे देखें?': 'answer_check_status',
                    'नया रजिस्ट्रेशन कैसे करें?': 'answer_new_registration',
                    'मुख्य मेनू': '__start__'
                }
            },
            'answer_pm_kisan_whatis': {
                'answer': '<b>PM-Kisan Samman Nidhi</b> के तहत, सरकार छोटे और सीमांत किसानों को हर साल ₹6,000 की आर्थिक सहायता देती है। यह पैसा ₹2,000 की तीन किश्तों में सीधे उनके बैंक खाते में आता है। <br><br><b>अधिक जानकारी के लिए, <a href="https://pmkisan.gov.in/homenew.aspx" target="_blank">इस ऑफिशियल लिंक पर क्लिक करें</a>।</b>',
                'options': {'और जानें (PM-Kisan)': 'menu_pm_kisan_expert', 'मुख्य मेनू': '__start__'}
            },
            'menu_eligibility': {
                'prompt': 'इस योजना के लिए पात्रता बहुत महत्वपूर्ण है। आप क्या जानना चाहेंगे?',
                'options': {
                    'कौन पात्र है (Eligible)?': 'answer_eligible',
                    'कौन पात्र नहीं है (Ineligible)?': 'answer_ineligible',
                    'PM-Kisan मेनू': 'menu_pm_kisan_expert'
                }
            },
            'answer_eligible': {
                'answer': 'सभी छोटे और सीमांत किसान परिवार जिनके पास खेती योग्य भूमि है, वे इस योजना के लिए पात्र हैं।',
                'options': {'और जानें (पात्रता)': 'menu_eligibility', 'मुख्य मेनू': '__start__'}
            },
            'answer_ineligible': {
                'answer': 'ये लोग पात्र नहीं हैं: <br> • संस्थागत भूमिधारक <br> • डॉक्टर, इंजीनियर, वकील जैसे प्रोफेशनल्स <br> • ₹10,000 से अधिक मासिक पेंशन पाने वाले <br> • सरकारी कर्मचारी (चतुर्थ श्रेणी को छोड़कर)',
                'options': {'और जानें (पात्रता)': 'menu_eligibility', 'मुख्य मेनू': '__start__'}
            },
            'answer_ekyc': {
                'answer': '<b>eKYC कराना अनिवार्य है!</b> आप इसे दो तरीकों से कर सकते हैं: <br> 1. <b>OTP आधारित:</b> PM-Kisan वेबसाइट पर जाकर अपने आधार से जुड़े मोबाइल नंबर पर OTP मंगाकर। <br> 2. <b>बायोमेट्रिक आधारित:</b> अपने नज़दीकी CSC (कॉमन सर्विस सेंटर) पर जाकर अंगूठा लगाकर।',
                'options': {'PM-Kisan मेनू': 'menu_pm_kisan_expert', 'मुख्य मेनू': '__start__'}
            },
            'answer_check_status': {
                'prompt': 'आप PM-Kisan वेबसाइट पर "Know Your Status" पर क्लिक करके अपना स्टेटस देख सकते हैं। इसके लिए आपको अपना रजिस्ट्रेशन नंबर या मोबाइल नंबर डालना होगा।',
                'options': {
                    'रजिस्ट्रेशन नंबर कैसे पता करें?': 'answer_find_reg_no',
                    'PM-Kisan मेनू': 'menu_pm_kisan_expert'
                }
            },
            'answer_find_reg_no': {
                'answer': 'अगर आपको अपना रजिस्ट्रेशन नंबर नहीं पता, तो स्टेटस पेज पर "Know your registration no." लिंक पर क्लिक करें। वहां अपना मोबाइल या आधार नंबर डालकर आप इसे पता कर सकते हैं।',
                'options': {'PM-Kisan मेनू': 'menu_pm_kisan_expert', 'मुख्य मेनू': '__start__'}
            },
            'answer_new_registration': {
                'answer': 'नए रजिस्ट्रेशन के लिए PM-Kisan वेबसाइट पर "New Farmer Registration" पर क्लिक करें। आपको अपना आधार नंबर, मोबाइल नंबर, और ज़मीन के कागजात (खतौनी) की जानकारी भरनी होगी।',
                'options': {'PM-Kisan मेनू': 'menu_pm_kisan_expert', 'मुख्य मेनू': '__start__'}
            },

            # === Baaki ke menus waise hi rahenge... ===
            'menu_yojana': {
                'prompt': 'आप किस अन्य सरकारी योजना के बारे में जानना चाहते हैं?',
                'options': {
                    'फसल बीमा योजना': 'menu_fasal_bima', 'किसान क्रेडिट कार्ड (KCC)': 'menu_kcc', 'लोन और सब्सिडी': 'menu_loan', 'मुख्य मेनू': '__start__'
                }
            },
            # ...(Yahan baaki saare purane menus aur answers paste kar dein)...
            'menu_fasal': { 'prompt': '...'},
            'menu_pashudhan': { 'prompt': '...'},
            'menu_mandi': { 'prompt': '...'},
            'menu_salah': { 'prompt': '...'},
        }

        bot_response_data = {}
        
        if user_input in KISAN_SAHAYAK_TREE:
            bot_response_data = KISAN_SAHAYAK_TREE[user_input]
        else:
            answer = "मैं यह समझ नहीं पाया। कृपया दिए गए विकल्पों में से एक चुनें।"
            bot_response_data = {'answer': answer, 'options': {'मुख्य मेनू': '__start__'}}

        if user_input not in KISAN_SAHAYAK_TREE:
            chat_message = ChatMessage(
                user=request.user,
                user_message=user_input,
                bot_response=bot_response_data.get('answer', bot_response_data.get('prompt', ''))
            )
            chat_message.save()

        return JsonResponse(bot_response_data)
    
    return JsonResponse({'error': 'Invalid request'}, status=400)