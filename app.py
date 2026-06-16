from telebot.types import InlineKeyboardButton, InlineKeyboardMarkup
from telebot import types
import requests
import telebot
import sqlite3
import html
import json
import os
import re
import urllib3

# ============================================================
#  KHÔNG THAY ĐỔI BẢN QUYỀN - NẾU COPY HÃY GHI NGUỒN @VIPCODE3
# ============================================================
import os
VIPCODE3 = os.getenv('BOT_TOKEN', 'PASTE_YOUR_BOT_TOKEN_HERE')   # Token bot
ch = 'bsrhammat'                                             # Username kênh không @
ID = 8742865272                                              # ID admin (số nguyên)
ADMIN = [8742865272]                                         # Danh sách admin (số nguyên)
API = "https://zecora0.serv00.net/fake.php"
# ============================================================

zo = telebot.TeleBot(VIPCODE3)
owner = zo.get_chat(ID)
us = owner.username
conn = sqlite3.connect('channels.db', check_same_thread=False)
cursor = conn.cursor()
cursor.execute('''CREATE TABLE IF NOT EXISTS channels (id INTEGER PRIMARY KEY, channel_name TEXT, invite_link TEXT)''')
data = {}
current_messages = {}
current_message_index = {}

if not os.path.exists('data'):
    os.makedirs('data')
if not os.path.exists('data/data.json'):
    with open('data/data.json', 'w') as f:
        json.dump({}, f)
with open('data/data.json', 'r') as f:
    try:
        data = json.load(f)
    except:
        data = {}

# ============================================================
#  HÀM API & TIỆN ÍCH
# ============================================================
def call_api(endpoint, params=None, token=None):
    if params is None:
        params = {}
    url = f"{API}?mail={endpoint}"
    if token:
        params['token'] = token
    if params:
        url += '&' + '&'.join([f"{k}={v}" for k, v in params.items()])
    try:
        response = requests.get(
            url,
            verify=False,
            timeout=30,
            headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'}
        )
        if response.status_code == 200:
            return response.json()
        else:
            return {'success': False, 'error': f'Kết nối máy chủ thất bại: {response.status_code}'}
    except Exception as e:
        return {'success': False, 'error': f'Kết nối máy chủ thất bại: {str(e)}'}

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

def format_file_size(bytes):
    if bytes == 0:
        return "0 B"
    sizes = ['B', 'KB', 'MB', 'GB']
    i = 0
    while bytes >= 1024 and i < len(sizes) - 1:
        bytes /= 1024.0
        i += 1
    return f"{round(bytes, 2)} {sizes[i]}"

def save_data():
    with open('data/data.json', 'w') as f:
        json.dump(data, f)

def display_message(chat_id, message_id, current_index, total_messages, message, email):
    body_text = html.unescape(message.get('body_text', 'Không có nội dung'))
    from_email = html.unescape(message.get('from', 'Người gửi không xác định'))
    subject = html.unescape(message.get('subject', 'Không có chủ đề'))
    to_email = message.get('to', email)
    created_at = message.get('created_at', 'Không xác định')
    attachments_text = ""
    if message.get('attachments'):
        attachments_text = "\n• Tệp đính kèm:\n"
        for attachment in message['attachments']:
            attachment_name = html.unescape(attachment.get('name', 'Tệp không có tên'))
            attachment_size = format_file_size(attachment.get('size', 0))
            has_preview = ' (có xem trước)' if attachment.get('has_preview') else ''
            attachments_text += f"  • {attachment_name} - {attachment_size}{has_preview}\n"

    navigation_buttons = []
    if total_messages > 1:
        if current_index > 0:
            navigation_buttons.append(types.InlineKeyboardButton('←', callback_data=f'prevmsg:{current_index}'))
        else:
            navigation_buttons.append(types.InlineKeyboardButton(' ', callback_data='none'))
        navigation_buttons.append(types.InlineKeyboardButton(f'{current_index + 1}/{total_messages}', callback_data='none'))
        if current_index < total_messages - 1:
            navigation_buttons.append(types.InlineKeyboardButton('→', callback_data=f'nextmsg:{current_index}'))
        else:
            navigation_buttons.append(types.InlineKeyboardButton(' ', callback_data='none'))

    keyboard = []
    if navigation_buttons:
        keyboard.append(navigation_buttons)
    keyboard.append([types.InlineKeyboardButton('⟳ Cập nhật ⟳', callback_data=f'refresh:{email}')])
    keyboard.append([types.InlineKeyboardButton('• Quay lại •', callback_data='back2')])

    message_text = f"""
• 📜 Tin nhắn {current_index + 1} của {total_messages}
---------------------------------
• ↩️ Từ: {from_email}
• ↪️ Đến: {to_email}
• 🛎 Thời gian: {created_at}
• 🧾 Chủ đề: {subject}
• 💬 Tin nhắn: {body_text}
{attachments_text}
    """
    markup = types.InlineKeyboardMarkup(keyboard)
    zo.edit_message_text(
        message_text,
        chat_id,
        message_id,
        reply_markup=markup
    )

# ============================================================
#  KIỂM TRA ĐĂNG KÝ KÊNH
# ============================================================
def subscs(user_id):
    channels = cursor.execute("SELECT channel_name, invite_link FROM channels").fetchall()
    for channel in channels:
        channel_username, invite_link = channel
        try:
            member_status = zo.get_chat_member(chat_id=channel_username, user_id=user_id).status
            if member_status not in ["member", "administrator", "creator"]:
                return False, invite_link
        except Exception as e:
            continue
    return True, None

def not_subscrip(message, invite_link):
    na = message.from_user.first_name
    if invite_link:
        channel_url = invite_link.replace('@', '')
        button = telebot.types.InlineKeyboardMarkup(row_width=1)
        subscribe_button = telebot.types.InlineKeyboardButton(text="Đăng ký", url=f"{channel_url}")
        button.add(subscribe_button)
        zo.reply_to(
            message,
            text=f'''
❕ | Xin lỗi người dùng thân mến {na}
❗️ | Bạn phải đăng ký kênh của nhà phát triển trước
❕ | Đăng ký rồi gửi /start 
==========================
🔗 - {invite_link}
==========================
''',
            disable_web_page_preview=True,
            reply_markup=button
        )

def not_subscrip1(call, invite_link):
    na = call.from_user.first_name
    if invite_link:
        channel_url = invite_link.replace('@', '')
        button = telebot.types.InlineKeyboardMarkup(row_width=1)
        subscribe_button = telebot.types.InlineKeyboardButton(text="Đăng ký", url=f"{channel_url}")
        button.add(subscribe_button)
        zo.edit_message_text(
            chat_id=call.message.chat.id,
            message_id=call.message.message_id,
            text=f'''
❕ | Xin lỗi người dùng thân mến {na}
❗️ | Bạn phải đăng ký kênh của nhà phát triển trước
❕ | Đăng ký rồi gửi /start 
==========================
🔗 - {invite_link}
==========================
''',
            disable_web_page_preview=True,
            reply_markup=button
        )
        zo.clear_step_handler(call.message)

# ============================================================
#  MENU CHÍNH
# ============================================================
@zo.callback_query_handler(func=lambda call: call.data == 'Back')
def show_settings(call):
    markup = types.InlineKeyboardMarkup(row_width=2)
    user = zo.get_chat(call.from_user.id)
    owner_name = user.first_name
    owner_link = f"[{owner_name}](tg://user?id={call.from_user.id})"
    k_add = types.InlineKeyboardButton('➕ Thêm kênh', callback_data='add_channel')
    k_remove = types.InlineKeyboardButton('➖ Xóa kênh', callback_data='remove_channel')
    k_show = types.InlineKeyboardButton('🗂 Danh sách kênh', callback_data='show_channels')
    k_delete_all = types.InlineKeyboardButton('🗑️ Xóa tất cả kênh', callback_data='delete_all_channels')
    markup.add(k_show)
    markup.add(k_add, k_remove)
    markup.add(k_delete_all)
    zo.edit_message_text(
        chat_id=call.message.chat.id,
        message_id=call.message.message_id,
        text=f'👤 *Bảng điều khiển Admin*:\n\n👑 Chào mừng {owner_link} đến với bảng điều khiển của bạn:',
        reply_markup=markup,
        parse_mode='Markdown'
    )
    zo.clear_step_handler(call.message)   # Đã sửa lỗi thiếu dấu ngoặc

@zo.message_handler(commands=['start'])
def vip1(message):
    is_subscribed, channel = subscs(message.from_user.id)
    if not is_subscribed:
        not_subscrip(message, channel)
        return
    chatid = message.chat.id
    if str(chatid) not in data:
        api1 = call_api('token')
        if api1.get('success'):
            data[str(chatid)] = api1['token']
            save_data()
    name1 = message.from_user.first_name
    name = f"[{name1}](tg://{message.from_user.id})"
    text = f'''
• Chào mừng bạn {name} 
• Đến với bot tạo email giả
• Có thể sử dụng cho tất cả các chương trình và trang web
    '''
    zeco = InlineKeyboardMarkup()
    rnd = InlineKeyboardButton("• Ngẫu nhiên •", callback_data='rndemail')
    cif = InlineKeyboardButton("• Tùy chỉnh •", callback_data='specifemail')
    mye = InlineKeyboardButton("• Xem email •", callback_data='myemail')
    dele = InlineKeyboardButton("• Xóa tất cả •", callback_data='deleteall1')
    ch1 = InlineKeyboardButton("• Kênh nguồn •", url=f"https://t.me/{ch}")
    ad = InlineKeyboardButton("• Nhà phát triển •", url=f"https://t.me/{us}")
    zeco.add(rnd, cif)
    zeco.add(mye)
    zeco.add(dele)
    zeco.add(ch1, ad)
    zo.reply_to(message, text, reply_markup=zeco, parse_mode='Markdown')

@zo.callback_query_handler(func=lambda call: call.data == 'back2')
def vip11(call):
    is_subscribed, channel = subscs(call.from_user.id)
    if not is_subscribed:
        not_subscrip1(call, channel)
        return
    chatid = call.message.chat.id
    messageid = call.message.message_id
    name = call.from_user.first_name
    name_tag = f"[{name}](tg://user?id={call.from_user.id})"
    text = f'''
• Chào mừng bạn {name_tag} 
• Đến với bot tạo email giả
• Có thể sử dụng cho tất cả các chương trình và trang web
'''
    zeco = InlineKeyboardMarkup()
    rnd = InlineKeyboardButton("• Ngẫu nhiên •", callback_data='rndemail')
    cif = InlineKeyboardButton("• Tùy chỉnh •", callback_data='specifemail')
    mye = InlineKeyboardButton("• Xem email •", callback_data='myemail')
    dele = InlineKeyboardButton("• Xóa tất cả •", callback_data='deleteall1')
    ch1 = InlineKeyboardButton("• Kênh nguồn •", url=f"https://t.me/{ch}")
    ad = InlineKeyboardButton("• Nhà phát triển •", url=f"https://t.me/{us}")
    zeco.add(rnd, cif)
    zeco.add(mye)
    zeco.add(dele)
    zeco.add(ch1, ad)
    zo.edit_message_text(text, chatid, messageid, parse_mode='Markdown', reply_markup=zeco)

# ============================================================
#  XÓA TẤT CẢ EMAIL
# ============================================================
@zo.callback_query_handler(func=lambda call: call.data == 'deleteall1')
def vip2(call):
    is_subscribed, channel = subscs(call.from_user.id)
    if not is_subscribed:
        not_subscrip1(call, channel)
        return
    chatid = call.message.chat.id
    message_id = call.message.message_id
    if str(chatid) not in data:
        api1 = call_api('token')
        if api1.get('success'):
            data[str(chatid)] = api1['token']
            save_data()
    token = data.get(str(chatid))
    api1 = call_api('my-emails', {}, token)
    confirm = InlineKeyboardButton("• Xác nhận •", callback_data="deleteall2")
    cancel = InlineKeyboardButton("• Hủy •", callback_data="back2")
    markup = InlineKeyboardMarkup()
    markup.add(confirm, cancel)
    if api1.get('success') and api1.get('emails'):
        email_count = len(api1['emails'])
        text = f"*⚠️ ¦ Bạn có chắc chắn muốn xóa tất cả email không? ({email_count}) ¦ ⚠️*"
        zo.edit_message_text(chat_id=chatid, message_id=message_id, text=text, reply_markup=markup, parse_mode='Markdown')
    else:
        zo.edit_message_text(chat_id=chatid, message_id=message_id, text="*❎ ¦ Không có email nào để xóa ¦ ❎*", reply_markup=markup, parse_mode='Markdown', disable_web_page_preview=True)

@zo.callback_query_handler(func=lambda call: call.data == 'deleteall2')
def vip3(call):
    is_subscribed, channel = subscs(call.from_user.id)
    if not is_subscribed:
        not_subscrip1(call, channel)
        return
    chatid = call.message.chat.id
    messageid = call.message.message_id
    token = data.get(str(chatid))
    api1 = call_api('delete-all', {}, token)
    back2 = InlineKeyboardButton("• Quay lại •", callback_data='back2')   # Đã sửa Back2 -> back2
    zeco = InlineKeyboardMarkup()
    zeco.add(back2)
    if api1.get('success'):
        text = "*✅ ¦ Đã xóa tất cả email thành công ¦ ✅*"
        zo.edit_message_text(chat_id=chatid, message_id=messageid, text=text, parse_mode='Markdown', disable_web_page_preview=True, reply_markup=zeco)
    else:
        errormsg = api1.get('error', 'Lỗi không xác định')
        text = f"*❌ ¦ Xóa email thất bại : {errormsg} ¦ ❌*"
        zo.edit_message_text(chat_id=chatid, message_id=messageid, text=text, parse_mode='Markdown', disable_web_page_preview=True, reply_markup=zeco)

# ============================================================
#  TẠO EMAIL NGẪU NHIÊN
# ============================================================
@zo.callback_query_handler(func=lambda call: call.data == 'rndemail')
def vip4(call):
    is_subscribed, channel = subscs(call.from_user.id)
    if not is_subscribed:
        not_subscrip1(call, channel)
        return
    chatid = call.message.chat.id
    messageid = call.message.message_id
    token = data.get(str(chatid))
    api1 = call_api('random', {}, token)
    if api1.get('success'):
        email = api1['email']
        zo1 = InlineKeyboardButton('• Lấy tin nhắn •', callback_data=f'getemails:{email}')
        zo2 = InlineKeyboardButton('• Xóa email •', callback_data=f'confirm_delete:{email}')
        zo3 = InlineKeyboardButton('• Quay lại •', callback_data='back2')
        zeco = InlineKeyboardMarkup()
        zeco.add(zo1, zo2)
        zeco.add(zo3)
        text = (
            f"*✅ ¦ Email của bạn đã sẵn sàng để nhận tin nhắn:*\n"
            f"*============================*\n"
            f"*¦ {email} ¦*\n"
            f"*============================*\n"
            f"📪 ¦ Bây giờ bạn có thể nhận tin nhắn từ tất cả các trang web"
        )
        zo.edit_message_text(chat_id=chatid, message_id=messageid, text=text, parse_mode='Markdown', disable_web_page_preview=True, reply_markup=zeco)
    else:
        zo1 = InlineKeyboardButton('• Quay lại •', callback_data='back2')
        zeco = InlineKeyboardMarkup()
        zeco.add(zo1)
        zo.edit_message_text(chat_id=chatid, message_id=messageid, text="*❌ ¦ Tạo email thất bại ¦ ❌*", parse_mode='Markdown', reply_markup=zeco)

# ============================================================
#  TẠO EMAIL TÙY CHỈNH
# ============================================================
@zo.callback_query_handler(func=lambda call: call.data == 'specifemail')
def vip5(call):
    is_subscribed, channel = subscs(call.from_user.id)
    if not is_subscribed:
        not_subscrip1(call, channel)
        return
    chatid = call.message.chat.id
    message_id = call.message.message_id
    token = data.get(str(chatid))
    api1 = call_api('domains', {}, token)
    if api1.get('success') and api1.get('domains'):
        zeco = InlineKeyboardMarkup(row_width=2)
        buttons = []
        for domain in api1['domains']:
            buttons.append(InlineKeyboardButton(domain['name'], callback_data=f'domainis:{domain["name"]}'))
        for i in range(0, len(buttons), 2):
            if i + 1 < len(buttons):
                zeco.add(buttons[i], buttons[i+1])
            else:
                zeco.add(buttons[i])
        zo2 = InlineKeyboardButton('• Quay lại •', callback_data='back2')
        zeco.add(zo2)
        zo.edit_message_text("*📑 ¦ Vui lòng chọn tên miền bạn muốn:*", chat_id=chatid, message_id=message_id, parse_mode='Markdown', disable_web_page_preview=True, reply_markup=zeco)
    else:
        zeco = InlineKeyboardMarkup()
        zo1 = InlineKeyboardButton('• Quay lại •', callback_data='back2')
        zeco.add(zo1)
        zo.edit_message_text("*❌ ¦ Lấy danh sách tên miền thất bại ¦ ❌*", chat_id=chatid, message_id=message_id, parse_mode='Markdown', reply_markup=zeco)

@zo.callback_query_handler(func=lambda call: call.data.startswith('domainis:'))
def vip6(call):
    chat_id = call.message.chat.id
    message_id = call.message.message_id
    if str(chat_id) not in data:
        api1 = call_api('token')
        if api1.get('success'):
            data[str(chat_id)] = api1['token']
            save_data()
    domain = call.data.split(':', 1)[1]
    data[f'{chat_id}_domain'] = domain
    save_data()
    zeco = InlineKeyboardMarkup()
    zeco.add(InlineKeyboardButton('• Quay lại •', callback_data='back2'))
    text = (
        f"*✅ ¦ Đã chọn tên miền thành công ¦ ✅*\n"
        f"*============================*\n"
        f"*¦ {domain} ¦*\n"
        f"*============================*\n"
        f"🏷 ¦ Bây giờ hãy gửi tên email:"
    )
    zo.edit_message_text(text, chat_id=chat_id, message_id=message_id, parse_mode='Markdown', disable_web_page_preview=True, reply_markup=zeco)

# ============================================================
#  XEM EMAIL ĐÃ TẠO
# ============================================================
@zo.callback_query_handler(func=lambda call: call.data == 'myemail')
def vip7(call):
    chatid = call.message.chat.id
    messageid = call.message.message_id
    if str(chatid) not in data:
        api1 = call_api('token')
        if api1.get('success'):
            data[str(chatid)] = api1['token']
            save_data()
    token = data.get(str(chatid))
    api1 = call_api('my-emails', {}, token)
    if api1.get('success') and api1.get('emails'):
        zeco = InlineKeyboardMarkup()
        for email in api1['emails']:
            zo_btn = InlineKeyboardButton(email, callback_data=f'selectmail:{email}')
            zeco.add(zo_btn)
        zo1 = InlineKeyboardButton('• Quay lại •', callback_data='back2')
        zeco.add(zo1)
        zo.edit_message_text("*🗂 ¦ Bạn có các email sau ¦ 🗂*", chatid, messageid, parse_mode='Markdown', reply_markup=zeco)
    else:
        zeco = InlineKeyboardMarkup()
        zo1 = InlineKeyboardButton('• Quay lại •', callback_data='back2')
        zeco.add(zo1)
        zo.edit_message_text("*⚠️ ¦ Không có email nào để hiển thị ¦ ⚠️*", chatid, messageid, parse_mode='Markdown', reply_markup=zeco)

# ============================================================
#  XỬ LÝ EMAIL CỤ THỂ (XEM, XÓA, LẤY TIN NHẮN)
# ============================================================
@zo.callback_query_handler(func=lambda call: call.data.startswith('selectmail:'))
def handle_selectmail(call):
    chatid = call.message.chat.id
    messageid = call.message.message_id
    email = call.data.split(':', 1)[1]
    zeco = InlineKeyboardMarkup()
    zo1 = InlineKeyboardButton('• Lấy tin nhắn •', callback_data=f'getemails:{email}')
    zo2 = InlineKeyboardButton('• Xóa email •', callback_data=f'confirm_delete:{email}')
    zo3 = InlineKeyboardButton('• Quay lại •', callback_data='back2')
    zeco.add(zo1, zo2)
    zeco.add(zo3)
    zo.edit_message_text(f"*• Email đã chọn\n•* `{email}`", chatid, messageid, parse_mode='Markdown', disable_web_page_preview=True, reply_markup=zeco)

@zo.callback_query_handler(func=lambda call: call.data.startswith('confirm_delete:'))
def handle_confirm_delete(call):
    chatid = call.message.chat.id
    messageid = call.message.message_id
    email = call.data.split(':', 1)[1]
    zeco = InlineKeyboardMarkup()
    zo1 = InlineKeyboardButton('• Xác nhận •', callback_data=f'delete:{email}')
    zo2 = InlineKeyboardButton('• Hủy •', callback_data='back2')
    zeco.add(zo1, zo2)
    zo.edit_message_text(f"*⚠️ ¦ Bạn có chắc chắn muốn xóa email này không? ¦ ⚠️*\n`{email}`", chatid, messageid, parse_mode='Markdown', disable_web_page_preview=True, reply_markup=zeco)

@zo.callback_query_handler(func=lambda call: call.data.startswith('delete:'))
def handle_delete(call):
    chatid = call.message.chat.id
    messageid = call.message.message_id
    email = call.data.split(':', 1)[1]
    if str(chatid) not in data:
        api1 = call_api('token')
        if api1.get('success'):
            data[str(chatid)] = api1['token']
            save_data()
    token = data.get(str(chatid))
    api1 = call_api('delete-email', {'email': email}, token)
    zeco = InlineKeyboardMarkup()
    zo1 = InlineKeyboardButton('• Quay lại •', callback_data='back2')
    zeco.add(zo1)
    if api1.get('success'):
        zo.edit_message_text("*✅ ¦ Đã xóa email thành công khỏi máy chủ ¦ ✅*", chatid, messageid, parse_mode='Markdown', disable_web_page_preview=True, reply_markup=zeco)
    else:
        error_msg = api1.get('error', 'Lỗi không xác định')
        zo.edit_message_text(f"*❌ ¦ Xóa email thất bại : {error_msg} ¦ ❌*", chatid, messageid, parse_mode='Markdown', disable_web_page_preview=True, reply_markup=zeco)

@zo.callback_query_handler(func=lambda call: call.data.startswith('getemails:'))
def handle_getemails(call):
    chatid = call.message.chat.id
    messageid = call.message.message_id
    email = call.data.split(':', 1)[1]
    if str(chatid) not in data:
        api1 = call_api('token')
        if api1.get('success'):
            data[str(chatid)] = api1['token']
            save_data()
    token = data.get(str(chatid))
    zo.edit_message_text("⏳ ¦ Đang lấy tin nhắn, vui lòng đợi...", chatid, messageid, parse_mode='Markdown')
    api1 = call_api('messages', {'email': email}, token)
    if api1.get('success') and api1.get('messages'):
        total_messages = len(api1['messages'])
        current_messages[str(chatid)] = api1['messages']
        current_message_index[str(chatid)] = 0
        display_message(chatid, messageid, 0, total_messages, api1['messages'][0], email)
    else:
        zeco = InlineKeyboardMarkup()
        zo1 = InlineKeyboardButton('⟳ Cập nhật ⟳', callback_data=f'refresh:{email}')
        zo2 = InlineKeyboardButton('• Quay lại •', callback_data='back2')
        zeco.add(zo1)
        zeco.add(zo2)
        zo.edit_message_text("*📭 ¦ Không có tin nhắn trong email này ¦ 📭*", chatid, messageid, parse_mode='Markdown', reply_markup=zeco)

@zo.callback_query_handler(func=lambda call: call.data.startswith('refresh:'))
def handle_refresh(call):
    chatid = call.message.chat.id
    messageid = call.message.message_id
    email = call.data.split(':', 1)[1]
    if str(chatid) not in data:
        api1 = call_api('token')
        if api1.get('success'):
            data[str(chatid)] = api1['token']
            save_data()
    token = data.get(str(chatid))
    zo.edit_message_text("⏳ ¦ Đang kiểm tra tin nhắn mới, vui lòng đợi...", chatid, messageid, parse_mode='Markdown')
    api1 = call_api('messages', {'email': email}, token)
    if api1.get('success') and api1.get('messages'):
        total_messages = len(api1['messages'])
        current_messages[str(chatid)] = api1['messages']
        current_message_index[str(chatid)] = 0
        display_message(chatid, messageid, 0, total_messages, api1['messages'][0], email)
    else:
        zeco = InlineKeyboardMarkup()
        zo1 = InlineKeyboardButton('⟳ Cập nhật ⟳', callback_data=f'refresh:{email}')
        zo2 = InlineKeyboardButton('• Quay lại •', callback_data='back2')
        zeco.add(zo1)
        zeco.add(zo2)
        zo.edit_message_text("*📭 ¦ Không có tin nhắn mới trong email này ¦ 📭*", chatid, messageid, parse_mode='Markdown', reply_markup=zeco)

@zo.callback_query_handler(func=lambda call: call.data.startswith('prevmsg:') or call.data.startswith('nextmsg:'))
def handle_navigation(call):
    chatid = call.message.chat.id
    messageid = call.message.message_id
    if str(chatid) in current_messages:
        messages = current_messages[str(chatid)]
        current_index = current_message_index.get(str(chatid), 0)
        if call.data.startswith('prevmsg:') and current_index > 0:
            current_index -= 1
        elif call.data.startswith('nextmsg:') and current_index < len(messages) - 1:
            current_index += 1
        current_message_index[str(chatid)] = current_index
        email = messages[0].get('to', '')
        display_message(chatid, messageid, current_index, len(messages), messages[current_index], email)

# ============================================================
#  NHẬN TÊN EMAIL TÙY CHỈNH TỪ NGƯỜI DÙNG
# ============================================================
@zo.message_handler(func=lambda message: True)
def handle_messages(message):
    chatid = message.chat.id
    text = message.text
    if f'{chatid}_domain' in data:
        domain = data[f'{chatid}_domain']
        if re.search("[\u0600-\u06FF]", text):
            zo.send_message(chatid, "*⚠️ ¦ Tên không hợp lệ, vui lòng sử dụng tên khác* ¦ ⚠️", parse_mode='Markdown', reply_to_message_id=message.message_id)
        else:
            token = data.get(str(chatid))
            api1 = call_api('custom', {'name': text, 'domain': domain}, token)
            if f'{chatid}_domain' in data:
                del data[f'{chatid}_domain']
                save_data()
            if api1.get('success'):
                email = api1['email']
                zeco = InlineKeyboardMarkup()
                zo1 = InlineKeyboardButton('• Lấy tin nhắn •', callback_data=f'getemails:{email}')
                zo2 = InlineKeyboardButton('• Xóa email •', callback_data=f'confirm_delete:{email}')
                zo3 = InlineKeyboardButton('• Quay lại •', callback_data='back2')
                zeco.add(zo1, zo2)
                zeco.add(zo3)
                text = f"*✅ ¦ Email của bạn đã sẵn sàng để nhận tin nhắn:*\n*============================*\n*¦ {email} ¦*\n*============================*\n📪 ¦ Bây giờ bạn có thể nhận tin nhắn từ tất cả các trang web"
                zo.send_message(chatid, text, parse_mode='Markdown', disable_web_page_preview=True, reply_to_message_id=message.message_id, reply_markup=zeco)
            else:
                zo.send_message(chatid, "*❌ ¦ Tạo email thất bại ¦ ❌*", parse_mode='Markdown', reply_to_message_id=message.message_id)

# ============================================================
#  QUẢN LÝ KÊNH (ADMIN)
# ============================================================
@zo.message_handler(commands=['admin'])
def admin_command(message):
    user_id = message.from_user.id
    if user_id in ADMIN:
        markup = types.InlineKeyboardMarkup(row_width=2)
        user = zo.get_chat(message.from_user.id)
        owner_name = user.first_name
        owner_link = f"[{owner_name}](tg://user?id={message.from_user.id})"
        k_add = types.InlineKeyboardButton('➕ Thêm kênh', callback_data='add_channel')
        k_remove = types.InlineKeyboardButton('➖ Xóa kênh', callback_data='remove_channel')
        k_show = types.InlineKeyboardButton('🗂 Danh sách kênh', callback_data='show_channels')
        k_delete_all = types.InlineKeyboardButton('🗑️ Xóa tất cả kênh', callback_data='delete_all_channels')
        markup.add(k_show)
        markup.add(k_add, k_remove)
        markup.add(k_delete_all)
        zo.reply_to(message, text=f'👤 *Bảng điều khiển Admin*:\n\n👑 Chào mừng {owner_link} đến với bảng điều khiển của bạn:', reply_markup=markup, parse_mode='Markdown')

@zo.callback_query_handler(func=lambda call: True)
def callback_handler(call):
    markup = types.InlineKeyboardMarkup()
    back_button = types.InlineKeyboardButton("• Quay lại •", callback_data='Back')
    markup.add(back_button)

    if call.data == 'add_channel':
        zo.edit_message_text(chat_id=call.message.chat.id, message_id=call.message.message_id, text='🔹 Vui lòng gửi tên người dùng kênh với (@) để thêm:', reply_markup=markup)
        zo.register_next_step_handler(call.message, add_channel)

    elif call.data == 'remove_channel':
        markup = types.InlineKeyboardMarkup()
        markup.add(types.InlineKeyboardButton("• Quay lại •", callback_data='Back'))
        zo.edit_message_text(chat_id=call.message.chat.id, message_id=call.message.message_id, text='🔸 Vui lòng gửi tên người dùng kênh với (@) để xóa:', reply_markup=markup)
        zo.register_next_step_handler(call.message, remove_channel)

    elif call.data == 'delete_all_channels':
        confirmation_markup = types.InlineKeyboardMarkup()
        confirmation_markup.add(
            types.InlineKeyboardButton("✔️ | Xác nhận xóa | ✔️", callback_data='confirm_delete_all'),
            types.InlineKeyboardButton("❌ | Hủy | ❌", callback_data='cancel_delete')
        )
        confirmation_text = '⚠️ | *Bạn có chắc chắn muốn xóa tất cả các kênh và nhóm không?*\n✨ | *Quá trình xóa sẽ được thực hiện vĩnh viễn*'
        zo.edit_message_text(chat_id=call.message.chat.id, message_id=call.message.message_id, text=confirmation_text, parse_mode='Markdown', reply_markup=confirmation_markup)

    elif call.data == 'confirm_delete_all':
        cursor.execute('SELECT channel_name FROM channels')
        channels = cursor.fetchall()
        if channels:
            deletes_text = '👑 | Thân chủ nhân 😊❤️\n✔️ | *Đã xóa tất cả các kênh thành công*\n🗑️ | *Các kênh đã xóa:*\n— — — — — — — — — — —\n'
            for channel in channels:
                deletes_text += f'👉 | {channel[0]}\n'
            deletes_text += '— — — — — — — — — — —'
            cursor.execute('DELETE FROM channels')
            conn.commit()
            zo.edit_message_text(chat_id=call.message.chat.id, message_id=call.message.message_id, text=deletes_text, parse_mode='Markdown', reply_markup=markup)
        else:
            zo.edit_message_text(chat_id=call.message.chat.id, message_id=call.message.message_id, text='⚠️ | Thân chủ nhân 🌚❤️\n❌ | *Không có kênh nào để xóa*\n— — — — — — — — — — —', parse_mode='Markdown', reply_markup=markup)

    elif call.data == 'cancel_delete':
        zo.edit_message_text(chat_id=call.message.chat.id, message_id=call.message.message_id, text='😮‍💨 | *Đã hủy quá trình xóa* | 😮‍💨', parse_mode='Markdown', reply_markup=markup)

    elif call.data == 'show_channels':
        cursor.execute("SELECT channel_name FROM channels")
        channels = cursor.fetchall()
        markup = types.InlineKeyboardMarkup()
        if channels:
            show_text = '📋 Kênh đăng ký bắt buộc:'
            for channel in channels:
                channel_name = channel[0].replace("@", "")
                button = types.InlineKeyboardButton(text=f'🔹 {channel_name}', url=f'https://t.me/{channel_name}')
                markup.add(button)
            markup.add(types.InlineKeyboardButton("• Quay lại •", callback_data='Back'))
            zo.edit_message_text(chat_id=call.message.chat.id, message_id=call.message.message_id, text=show_text, reply_markup=markup)
        else:
            markup.add(types.InlineKeyboardButton("• Quay lại •", callback_data='Back'))
            zo.edit_message_text(chat_id=call.message.chat.id, message_id=call.message.message_id, text='❌ ¦ Hiện không có kênh nào được đăng ký ¦ ❌', reply_markup=markup)

def add_channel(message):
    channel_name = message.text.strip()
    if not channel_name.startswith('@'):
        channel_name = '@' + channel_name
    try:
        chat_info = zo.get_chat(channel_name)
        if chat_info.type not in ['channel', 'supergroup', 'group']:
            markup = types.InlineKeyboardMarkup()
            markup.add(types.InlineKeyboardButton("• Quay lại •", callback_data='Back'))
            zo.reply_to(message, '❌ ¦ Tên người dùng phải là kênh hoặc nhóm ¦ ❌', reply_markup=markup, parse_mode='Markdown')
            return
        chat_members = zo.get_chat_administrators(channel_name)
        bot_is_admin = any(member.user.id == zo.get_me().id for member in chat_members)
        if not bot_is_admin:
            markup = types.InlineKeyboardMarkup()
            markup.add(types.InlineKeyboardButton("• Quay lại •", callback_data='Back'))
            zo.reply_to(message, '🚫 ¦ Bot phải là quản trị viên trong kênh hoặc nhóm ¦ 🚫', reply_markup=markup, parse_mode='Markdown')
            return
        cursor.execute("SELECT * FROM channels WHERE channel_name = ?", (channel_name,))
        channel = cursor.fetchone()
        if channel:
            markup = types.InlineKeyboardMarkup()
            markup.add(types.InlineKeyboardButton("• Quay lại •", callback_data='Back'))
            Zo_text = f'👑 | Thân chủ nhân 😢💔\n❌ | Kênh đã tồn tại \n— — — — — — — — — — —\n - {channel_name}\n— — — — — — — — — — —'
            zo.reply_to(message, Zo_text, reply_markup=markup)
        else:
            invite_link = zo.export_chat_invite_link(chat_info.id)
            cursor.execute("INSERT INTO channels (channel_name, invite_link) VALUES (?, ?)", (channel_name, invite_link))
            conn.commit()
            markup = types.InlineKeyboardMarkup()
            markup.add(types.InlineKeyboardButton("• Quay lại •", callback_data='Back'))
            Zo_text = f'👑 | Thân chủ nhân 😊❤️\n✔ | Đã thêm kênh thành công \n— — — — — — — — — — —\n - {channel_name}\n🔗 | Link mời: {invite_link}\n— — — — — — — — — — —'
            zo.reply_to(message, Zo_text, reply_markup=markup)
    except telebot.apihelper.ApiException as e:
        markup = types.InlineKeyboardMarkup()
        markup.add(types.InlineKeyboardButton("• Quay lại •", callback_data='Back'))
        if "chat not found" in e.description:
            zo.reply_to(message, '❌ ¦ Tên kênh hoặc nhóm không chính xác ¦ ❌', reply_markup=markup, parse_mode='Markdown')
        elif "Forbidden: bot was kicked" in e.description:
            zo.reply_to(message, '🚫 ¦ Bot bị cấm khỏi nhóm hoặc kênh ¦ 🚫', reply_markup=markup, parse_mode='Markdown')
        else:
            zo.reply_to(message, f'Lỗi: {e.description}', reply_markup=markup)
    except Exception as e:
        markup = types.InlineKeyboardMarkup()
        markup.add(types.InlineKeyboardButton("• Quay lại •", callback_data='Back'))
        zo.reply_to(message, f'Đã xảy ra lỗi: {str(e)}', reply_markup=markup, parse_mode='Markdown')

def remove_channel(message):
    channel_name = message.text.strip()
    with sqlite3.connect('channels.db') as conn_local:
        cursor_local = conn_local.cursor()
        cursor_local.execute("SELECT * FROM channels WHERE channel_name = ?", (channel_name,))
        channel = cursor_local.fetchone()
        if channel:
            cursor_local.execute("DELETE FROM channels WHERE channel_name = ?", (channel_name,))
            conn_local.commit()
            markup = types.InlineKeyboardMarkup()
            markup.add(types.InlineKeyboardButton("• Quay lại •", callback_data='Back'))
            Zo_text = f'👑 | Thân chủ nhân 😢💔\n✔ | Đã xóa kênh thành công \n— — — — — — — — — — —\n - {channel_name}\n— — — — — — — — — — —'
            zo.send_message(message.chat.id, text=Zo_text, reply_markup=markup)
        else:
            markup = types.InlineKeyboardMarkup()
            markup.add(types.InlineKeyboardButton("• Quay lại •", callback_data='Back'))
            Zo_text = f'👑 | Thân chủ nhân 🌚❤️\n❌ | Kênh không tồn tại để xóa \n— — — — — — — — — — —\n - {channel_name}\n— — — — — — — — — — —'
            zo.send_message(message.chat.id, text=Zo_text, reply_markup=markup)

print("🖤 Đừng nản lòng, hãy cố gắng cho đến khi nó hoạt động 🖤")
zo.delete_webhook()
zo.infinity_polling()