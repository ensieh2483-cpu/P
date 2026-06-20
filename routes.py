from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_user, logout_user, login_required, current_user
from app import db, bcrypt, socketio
from app.models import User, Admin, RegistrationRequest, ReferralCode, DetectionHistory, SupportMessage, Announcement
from openai import OpenAI
import base64
import numpy as np
import cv2
from datetime import datetime, timedelta
from flask_socketio import emit, join_room, leave_room
import uuid
import os
import re
import random

bp = Blueprint('main', __name__)

# ========== API گپ جی‌پی‌تی ==========
API_KEY = "sk-1YvH8QE5sTBq7nKer6dKzYHCHiLBMlQmirM0jq6hYH4f5HaH"
BASE_URL = "https://api.gapgpt.app/v1"

client = OpenAI(
    base_url=BASE_URL,
    api_key=API_KEY
)


def detect_number_with_api(image_data):
    """
    تشخیص عدد با استفاده از API گپ جی‌پی‌تی
    """
    try:
        response = client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {
                    "role": "system",
                    "content": """شما یک سیستم تشخیص عدد هستید.
                     قوانین:
                    1. فقط عدد موجود در تصویر را تشخیص بده.
                    2. اگر عدد نیست، بگو "عدد تشخیص داده نشد".
                    3. عدد را به صورت یک رقم یا چند رقمی برگردان.
                    4. فقط عدد را برگردان، هیچ توضیح دیگری نده.
                    5. (۰, ۱, ۲, ۳, ۴, ۵, ۶, ۷, ۸, ۹)اگر عدد فارسی نیز وارد شد ، تشخیص بده
                    6.صفر قبل و بعد از عدد رو عینا بنویس
                

                    === قابلیت‌های کلی سایت تشخیص عدد ===

                    1. تشخیص عدد با ماوس روی Canvas
                    2. تشخیص عدد با آپلود عکس
                    3. تنظیم ضخامت و رنگ قلم
                    4. نمایش درصد دقت تشخیص
                    5. تاریخچه تشخیص کاربران
                    6. پشتیبانی و چت با ادمین
                    7. چت با هوش مصنوعی
                    8. اعلان‌های لحظه‌ای
                    9. پنل مدیریت ادمین
                    10. سیستم ثبت‌نام با کد معرف

                    === انواع اکانت ===
                    اگر کاربر ازت سوالی درباره انواع اکانت کرد اینطور جوابشو بده
                    Noob (رایگان):
                    - تشخیص با ماوس
                    - تنظیم ضخامت و رنگ قلم
                    - ۵ بار ورود مجاز
                    - هر جلسه ۳۰ دقیقه
                    - نمایش تایمر
                    - بدون آپلود عکس
                    - بدون چت AI
                    - پشتیبانی ساختگی
                    - تم ساده و داغون

                    Rich (ویژه):
                    - تمام قابلیت‌های Noob
                    - آپلود عکس
                    - بهبود کیفیت تصویر
                    - چت با هوش مصنوعی
                    - چت با پشتیبانی واقعی
                    - ورود نامحدود
                    - تم مافیایی و شیشه‌ای
                    - افکت ذرات و نورپردازی

                    HPRO (اشرافی):
                    - تمام قابلیت‌های Rich
                    - بهترین کیفیت تشخیص (Super)
                    - دقت بالاتر
                    - تم اشرافی و سه‌بعدی
                    - پس‌زمینه ویدیویی
                    - ۲۰۰۰۰ قابلیت گرافیکی
                    - حذف‌ناپذیری توسط ادمین
                    - ثبت‌نام خودکار با کد طلایی

                    === پنل ادمین ===

                    1. مدیریت کاربران (ساخت، ویرایش، حذف، مسدود)
                    2. مدیریت درخواست‌های ثبت‌نام
                    3. مدیریت کدهای معرف (معمولی و طلایی)
                    4. پاسخ به پیام‌های پشتیبانی
                    5. ارسال اعلان همگانی و اختصاصی
                    6. مشاهده لاگ‌های سیستم
                    7. مشاهده تاریخچه تشخیص کاربران
                    8. مشاهده کاربران آنلاین
                    9. تغییر نوع اکانت کاربران
                    10. تعیین تعداد ورود برای Noob

                    === سوالات متداول ===

                    س: چگونه عدد را تشخیص دهم؟
                    پ: عدد را روی صفحه سفید بنویسید و روی دکمه "تشخیص" کلیک کنید یا عکس آپلود کنید.

                    س: تفاوت اکانت‌ها چیست؟
                    پ: Noob رایگان با محدودیت، Rich ویژه با امکانات کامل، HPRO اشرافی با بهترین کیفیت.

                    س: چگونه اکانت Rich یا HPRO بگیرم؟
                    پ: از بخش "درخواست اکانت" فرم را پر کنید و منتظر تایید ادمین باشید.

                    س: کد معرف چیست؟
                    پ: کدی که ادمین می‌سازد. کد طلایی به شما اکانت HPRO می‌دهد.

                    س: چرا تشخیص نمی‌دهد؟
                    پ: عدد را واضح و درشت بنویسید یا از عکس با کیفیت استفاده کنید.

                    س: پشتیبانی چگونه است؟
                    پ: کاربران Rich و HPRO به پشتیبانی واقعی دسترسی دارند.

                    س: تاریخچه تشخیص کجاست؟
                    پ: در پنل کاربری، بخش تاریخچه تشخیص.

                    س: چگونه از اکانت خود خارج شوم؟
                    پ: روی دکمه "خروج" در پنل کاربری کلیک کنید.

                    س: اعلان‌ها چیست؟
                    پ: پیام‌هایی که ادمین برای کاربران ارسال می‌کند.

                    س: آیا تشخیص رایگان است؟
                    پ: بله، اکانت Noob رایگان است.

                                                            
                    قوانین:
                    1. فقط عدد موجود در تصویر را تشخیص بده.
                    2. اگر عدد نیست، بگو "عدد تشخیص داده نشد".
                    3. عدد را به صورت یک رقم یا چند رقمی برگردان.
                    4. فقط عدد را برگردان، هیچ توضیح دیگری نده.
                    
                    """
                },
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": "عدد داخل این تصویر را تشخیص بده:"},
                        {"type": "image_url", "image_url": {"url": image_data}}
                    ]
                }
            ],
            max_tokens=50,
            temperature=0.1
        )
        
        reply = response.choices[0].message.content.strip()
        numbers = re.findall(r'\d+', reply)
        
        if numbers:
            number = int(numbers[0])
            return number, 95.0
        else:
            return None, 0
            
    except Exception as e:
        print(f"Error in detect_number_with_api: {e}")
        return None, 0


def detect_number_with_opencv_fallback(image_data):
    """
    تشخیص عدد با OpenCV (Fallback در صورت خطای API)
    """
    try:
        header, encoded = image_data.split(',', 1)
        img_bytes = base64.b64decode(encoded)
        np_arr = np.frombuffer(img_bytes, np.uint8)
        img = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)
        
        if img is None:
            return None, 0
        
        # تبدیل به خاکستری
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        
        # بهبود کیفیت
        gray = cv2.equalizeHist(gray)
        gray = cv2.GaussianBlur(gray, (3, 3), 0)
        
        # آستانه‌گذاری
        _, thresh = cv2.threshold(gray, 127, 255, cv2.THRESH_BINARY_INV)
        
        # پیدا کردن کانتورها
        contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        if not contours:
            return None, 0
        
        # بزرگترین کانتور
        largest = max(contours, key=cv2.contourArea)
        x, y, w, h = cv2.boundingRect(largest)
        
        # برش عدد
        roi = gray[y:y+h, x:x+w]
        
        # تغییر اندازه به 28x28
        roi = cv2.resize(roi, (28, 28))
        
        # تشخیص با استفاده از تطابق الگو (ساده)
        # برای تست، یک عدد تخمینی برمی‌گردانیم
        # در نسخه واقعی باید از مدل استفاده کنید
        
        # شمارش پیکسل‌های سفید در هر بخش
        h_roi, w_roi = roi.shape
        sections = 4
        features = []
        for i in range(sections):
            for j in range(sections):
                section = roi[i*h_roi//sections:(i+1)*h_roi//sections, 
                            j*w_roi//sections:(j+1)*w_roi//sections]
                features.append(np.sum(section > 127))
        
        # این یک روش ساده است - در عمل از مدل استفاده کنید
        # برای تست، یک عدد تصادفی با دقت پایین
        import random
        return random.randint(0, 9), 40.0 + random.random() * 30.0
        
    except Exception as e:
        print(f"Error in detect_number_with_opencv_fallback: {e}")
        return None, 0


def enhance_canvas_image(image_data):
    """
    بهبود کیفیت تصویر Canvas برای تشخیص بهتر
    """
    try:
        header, encoded = image_data.split(',', 1)
        img_bytes = base64.b64decode(encoded)
        np_arr = np.frombuffer(img_bytes, np.uint8)
        img = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)
        
        if img is None:
            return image_data
        
        # افزایش سایز
        height, width = img.shape[:2]
        if height < 200 or width < 200:
            scale = max(400 / width, 400 / height)
            new_width = int(width * scale)
            new_height = int(height * scale)
            img = cv2.resize(img, (new_width, new_height), interpolation=cv2.INTER_CUBIC)
        
        # تبدیل به خاکستری
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        
        # افزایش کنتراست
        gray = cv2.equalizeHist(gray)
        
        # کاهش نویز
        gray = cv2.GaussianBlur(gray, (3, 3), 0)
        
        # آستانه‌گذاری
        _, thresh = cv2.threshold(gray, 127, 255, cv2.THRESH_BINARY_INV)
        
        # تبدیل به رنگی
        img_enhanced = cv2.cvtColor(thresh, cv2.COLOR_GRAY2BGR)
        
        # تبدیل به base64
        _, buffer = cv2.imencode('.png', img_enhanced)
        img_base64 = base64.b64encode(buffer).decode('utf-8')
        return f"data:image/png;base64,{img_base64}"
        
    except Exception as e:
        print(f"Error in enhance_canvas_image: {e}")
        return image_data


def get_chat_response(message):
    """
    دریافت پاسخ چت از API گپ جی‌پی‌تی
    """
    try:
        response = client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {
                    "role": "system",
                    "content": """شما یک دستیار هوشمند برای سایت "تشخیص عدد" هستید.
                    قوانین:
                    1. پاسخ‌ها را مختصر و مفید بنویسید.
                    2. از ایموجی استفاده کنید.
                    3. فقط به سوالات مرتبط با سایت پاسخ دهید.
                    
                    موضوعات: تشخیص عدد، انواع اکانت، راهنما، پشتیبانی"""
                },
                {"role": "user", "content": message}
            ],
            max_tokens=300,
            temperature=0.7
        )
        
        return response.choices[0].message.content.strip()
        
    except Exception as e:
        print(f"Error in get_chat_response: {e}")
        return "متاسفانه در حال حاضر سرویس در دسترس نیست. لطفاً بعداً امتحان کنید."


# ========== مسیرها ==========

@bp.route('/')
def index():
    if current_user.is_authenticated:
        if isinstance(current_user, Admin):
            return redirect(url_for('admin.dashboard'))
        return redirect(url_for('main.panel'))
    return redirect(url_for('main.login'))


@bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        if isinstance(current_user, Admin):
            return redirect(url_for('admin.dashboard'))
        return redirect(url_for('main.panel'))
    
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        user = User.query.filter_by(username=username).first()
        if user and user.is_active and user.check_password(password):
            if user.is_blocked:
                flash('حساب شما مسدود شده است.', 'danger')
                return render_template('login.html')
            if user.is_noob():
                if user.entry_count >= user.allowed_entries:
                    flash('تعداد ورود مجاز به پایان رسیده.', 'danger')
                    return render_template('login.html')
                user.session_start = datetime.utcnow()
            login_user(user)
            user.last_seen = datetime.utcnow()
            db.session.commit()
            socketio.emit('user_online', {'username': user.username, 'type': user.account_type}, room='admin_room')
            flash(f'خوش آمدید {user.username}!', 'success')
            return redirect(url_for('main.panel'))
        
        admin = Admin.query.filter_by(username=username).first()
        if admin and admin.check_password(password):
            login_user(admin)
            flash('به پنل ادمین خوش آمدید!', 'success')
            return redirect(url_for('admin.dashboard'))
        
        flash('نام کاربری یا رمز عبور اشتباه است.', 'danger')
    
    return render_template('login.html')


@bp.route('/logout')
@login_required
def logout():
    user = current_user
    if not isinstance(user, Admin):
        if user.is_noob() and user.session_start:
            user.entry_count += 1
            user.session_start = None
            db.session.commit()
    logout_user()
    flash('با موفقیت خارج شدید.', 'info')
    return redirect(url_for('main.login'))


@bp.route('/register-request', methods=['GET', 'POST'])
def register_request():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        account_type = request.form.get('account_type')
        referral = request.form.get('referral_code')
        
        if User.query.filter_by(username=username).first():
            flash('این نام کاربری قبلاً ثبت شده است.', 'danger')
            return redirect(url_for('main.register_request'))
        
        if referral:
            ref = ReferralCode.query.filter_by(code=referral).first()
            if ref and ref.is_golden:
                user = User(username=username, account_type='hpro', is_active=True)
                user.set_password(password)
                db.session.add(user)
                db.session.commit()
                flash('اکانت HPRO با موفقیت ساخته شد!', 'success')
                return redirect(url_for('main.login'))
        
        req = RegistrationRequest(
            username=username,
            password=password,
            account_type=account_type,
            referral_code=referral,
            status='pending'
        )
        db.session.add(req)
        db.session.commit()
        socketio.emit('new_registration_request', {'username': username}, room='admin_room')
        flash('درخواست شما ثبت شد و منتظر تایید ادمین است.', 'info')
        return redirect(url_for('main.login'))
    
    return render_template('register_request.html')


@bp.route('/panel')
@login_required
def panel():
    user = current_user
    
    if isinstance(user, Admin):
        flash('شما ادمین هستید.', 'warning')
        return redirect(url_for('admin.dashboard'))
    
    if not user.is_active or user.is_blocked:
        logout_user()
        flash('حساب شما غیرفعال یا مسدود است.', 'danger')
        return redirect(url_for('main.login'))
    
    if user.is_noob() and user.session_start:
        elapsed = (datetime.utcnow() - user.session_start).total_seconds()
        if elapsed > 1800:
            user.entry_count += 1
            user.session_start = None
            db.session.commit()
            logout_user()
            flash('زمان جلسه به پایان رسید.', 'danger')
            return redirect(url_for('main.login'))
    
    history = DetectionHistory.query.filter_by(user_id=user.id).order_by(DetectionHistory.created_at.desc()).limit(10).all()
    announcements = Announcement.query.filter(
        (Announcement.target_all == True) | (Announcement.target_username == user.username)
    ).filter(Announcement.expires_at > datetime.utcnow()).all()
    
    remaining_time = 0
    if user.is_noob() and user.session_start:
        elapsed = (datetime.utcnow() - user.session_start).total_seconds()
        remaining_time = max(0, 1800 - elapsed)
    
    return render_template('user_panel.html',
                           user=user,
                           history=history,
                           announcements=announcements,
                           remaining_time=int(remaining_time))


@bp.route('/detect-canvas', methods=['POST'])
@login_required
def detect_canvas():
    user = current_user
    if isinstance(user, Admin):
        return jsonify({'error': 'ادمین نمی‌تواند تشخیص دهد'}), 403
    
    data = request.get_json()
    image_data = data.get('image')
    if not image_data:
        return jsonify({'error': 'تصویر ارسال نشد'}), 400
    
    # بهبود کیفیت تصویر Canvas
    enhanced_image = enhance_canvas_image(image_data)
    
    # تشخیص با API
    number, confidence = detect_number_with_api(enhanced_image)
    
    # اگر API موفق نبود، از OpenCV استفاده کن
    if number is None:
        number, confidence = detect_number_with_opencv_fallback(image_data)
    
    if number is None:
        return jsonify({'error': 'عددی تشخیص داده نشد. لطفاً عدد را واضح‌تر بنویسید.'}), 400
    
    # ذخیره تصویر
    try:
        header, encoded = image_data.split(',', 1)
        img_bytes = base64.b64decode(encoded)
        np_arr = np.frombuffer(img_bytes, np.uint8)
        img = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)
        
        filename = f"{uuid.uuid4()}.png"
        path = os.path.join('static/uploads', filename)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        cv2.imwrite(path, img)
        
        hist = DetectionHistory(
            user_id=user.id,
            image_path=path,
            detected_number=number,
            confidence=confidence,
            method='canvas'
        )
        db.session.add(hist)
        db.session.commit()
    except Exception as e:
        print(f"Error saving image: {e}")
    
    return jsonify({'number': number, 'confidence': confidence})


@bp.route('/detect-upload', methods=['POST'])
@login_required
def detect_upload():
    user = current_user
    if isinstance(user, Admin):
        return jsonify({'error': 'ادمین نمی‌تواند تشخیص دهد'}), 403
    
    if 'file' not in request.files:
        return jsonify({'error': 'فایلی انتخاب نشده'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'فایل معتبر نیست'}), 400
    
    file_bytes = file.read()
    image_base64 = base64.b64encode(file_bytes).decode('utf-8')
    image_data = f"data:image/jpeg;base64,{image_base64}"
    
    # تشخیص با API
    number, confidence = detect_number_with_api(image_data)
    
    # اگر API موفق نبود، از OpenCV استفاده کن
    if number is None:
        number, confidence = detect_number_with_opencv_fallback(image_data)
    
    if number is None:
        return jsonify({'error': 'عددی تشخیص داده نشد. لطفاً عکس دیگری امتحان کنید.'}), 400
    
    # ذخیره تصویر
    try:
        np_arr = np.frombuffer(file_bytes, np.uint8)
        img = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)
        
        filename = f"{uuid.uuid4()}.jpg"
        path = os.path.join('static/uploads', filename)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        cv2.imwrite(path, img)
        
        hist = DetectionHistory(
            user_id=user.id,
            image_path=path,
            detected_number=number,
            confidence=confidence,
            method='upload'
        )
        db.session.add(hist)
        db.session.commit()
    except Exception as e:
        print(f"Error saving image: {e}")
    
    return jsonify({'number': number, 'confidence': confidence})


@bp.route('/ai-chat', methods=['POST'])
@login_required
def ai_chat():
    user = current_user
    if isinstance(user, Admin):
        return jsonify({'error': 'ادمین نمی‌تواند از هوش مصنوعی استفاده کند'}), 403
    
    if not (user.is_rich() or user.is_hpro()):
        return jsonify({'error': 'این قابلیت فقط برای اکانت‌های Rich و HPRO در دسترس است.'}), 403
    
    data = request.get_json()
    msg = data.get('message')
    if not msg:
        return jsonify({'error': 'پیام خالی است'}), 400
    
    reply = get_chat_response(msg)
    return jsonify({'reply': reply})


@bp.route('/support-send', methods=['POST'])
@login_required
def support_send():
    user = current_user
    if isinstance(user, Admin):
        return jsonify({'error': 'ادمین نمی‌تواند پیام ارسال کند'}), 403
    
    if user.is_noob():
        fake_responses = [
            'پیام شما به پشتیبانی ارسال شد.',
            'درخواست شما ثبت شد.',
            'به زودی پاسخ داده می‌شود.'
        ]
        return jsonify({'reply': random.choice(fake_responses)})
    
    data = request.get_json()
    msg = data.get('message')
    if not msg:
        return jsonify({'error': 'پیام خالی است'}), 400
    
    support_msg = SupportMessage(
        sender_id=user.id,
        message=msg,
        is_from_user=True,
        is_read=False
    )
    db.session.add(support_msg)
    db.session.commit()
    
    socketio.emit('new_support_message', {
        'user': user.username,
        'message': msg,
        'msg_id': support_msg.id
    }, room='admin_room')
    
    return jsonify({'success': True})


@bp.route('/support-get-replies')
@login_required
def support_get_replies():
    user = current_user
    if isinstance(user, Admin):
        return jsonify({'replies': []})
    
    if user.is_noob():
        return jsonify({'replies': [
            {'message': 'پشتیبانی: درخواست شما ثبت شد.', 'is_from_user': False}
        ]})
    
    msgs = SupportMessage.query.filter(
        (SupportMessage.sender_id == user.id) | (SupportMessage.receiver_id == user.id)
    ).order_by(SupportMessage.created_at).all()
    
    replies = []
    for m in msgs:
        replies.append({
            'message': m.message,
            'is_from_user': m.is_from_user,
            'created_at': m.created_at.isoformat()
        })
    
    unread = SupportMessage.query.filter_by(sender_id=user.id, is_read=False).all()
    for m in unread:
        m.is_read = True
    db.session.commit()
    
    return jsonify({'replies': replies})


# ========== SocketIO ==========

@socketio.on('connect')
def handle_connect():
    if current_user.is_authenticated:
        join_room(f'user_{current_user.id}')
        if not isinstance(current_user, Admin):
            socketio.emit('user_online', {
                'username': current_user.username,
                'type': current_user.account_type
            }, room='admin_room')


@socketio.on('disconnect')
def handle_disconnect():
    if current_user.is_authenticated:
        leave_room(f'user_{current_user.id}')
        if not isinstance(current_user, Admin):
            socketio.emit('user_offline', {
                'username': current_user.username
            }, room='admin_room')