import logging
import random
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes, CallbackQueryHandler, MessageHandler, filters

# Enable logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Bot Token
TOKEN = "8710721069:AAFuxd3nmquCOHK3saQE2gr5QXERY0lLqqw"

# ==================== TEMPLATES ====================

# Product categories
CATEGORIES = {
    "fashion": "👗 အဝတ်အစား/Fashion",
    "beauty": "💄 အလှကုန်/Beauty",
    "food": "🍜 အစားအသောက်",
    "electronics": "📱 Electronics",
    "accessories": "💍 Accessories",
    "health": "💊 Health & Fitness",
    "home": "🏠 Home & Living",
    "baby": "👶 Baby & Kids",
    "shoes": "👟 ဖိနပ်/Shoes",
    "bags": "👜 အိတ်/Bags",
}

# TikTok Caption Templates
TIKTOK_TEMPLATES = {
    "fashion": [
        "✨ {product_name} ✨\n\n👗 Style အသစ်နဲ့ ဆွဲဆောင်မှု ရှိတဲ့ look ကို ဖန်တီးလိုက်ပါ!\n\n💰 Price: {price}\n📦 Free Delivery ရနိုင်\n📩 Order ရန် DM/Comment\n\n#FashionMyanmar #OnlineShopping #StyleMyanmar #OOTD #ဈေးဝယ် #{product_tag}",
        "🔥 {product_name} 🔥\n\nယခု trend ဖြစ်နေတဲ့ item! 😍\nQuality ကောင်းပြီး ဈေးလည်း သင့်တော်!\n\n💰 {price}\n🚚 Delivery: 1-3 ရက်\n📩 DM now!\n\n#TrendingFashion #MyanmarFashion #OnlineShop #ရောင်းမယ် #{product_tag}",
        "💫 New Arrival! 💫\n\n{product_name}\n\n✅ Quality ကောင်း\n✅ ဈေးသင့်\n✅ Size စုံ\n\n💰 {price}\n📩 Order: DM/Comment ပေးပါ\n\n#NewArrival #FashionMM #OnlineSale #အဝတ်အစား #{product_tag}",
    ],
    "beauty": [
        "💄 {product_name} 💄\n\n✨ အလှအပ ကို ဂရုစိုက်ချင်သူတွေအတွက်!\n\n🌟 Features:\n• Original product\n• Long lasting\n• Skin friendly\n\n💰 Price: {price}\n📩 Order ရန် DM\n\n#BeautyMyanmar #Skincare #Makeup #အလှကုန် #{product_tag}",
        "🌸 {product_name} 🌸\n\nBeauty secret ကို ဖော်ထုတ်လိုက်ပါ! 😍\n\n✅ 100% Original\n✅ Results guaranteed\n✅ Safe for all skin types\n\n💰 {price}\n🚚 Delivery available\n📩 DM to order\n\n#BeautyTips #SkincareRoutine #MyanmarBeauty #{product_tag}",
        "⭐ Best Seller! ⭐\n\n{product_name}\n\nCustomer reviews ကောင်းလွန်းလို့ ထပ်ဝင်လာပါပြီ!\n\n💰 {price}\n📦 Limited stock\n📩 မြန်မြန် DM ပေးပါ\n\n#BestSeller #Beauty #OnlineShopMM #{product_tag}",
    ],
    "food": [
        "🍜 {product_name} 🍜\n\nအရသာ ထူးခြားပြီး လတ်လတ်ဆတ်ဆတ်!\n\n🔥 အရသာ ကောင်းလွန်း\n📦 Packaging ကောင်း\n🚚 Delivery ရ\n\n💰 {price}\n📩 Order: DM/Comment\n\n#MyanmarFood #FoodDelivery #အစားအသောက် #Foodie #{product_tag}",
        "😋 {product_name} 😋\n\nစားကြည့်ရင် ထပ်မှာချင်မယ့် အရသာ!\n\n✅ Homemade\n✅ No preservatives\n✅ Fresh daily\n\n💰 {price}\n📩 DM to order\n🚚 Same day delivery\n\n#HomemadeFood #YangonFood #FoodMyanmar #{product_tag}",
    ],
    "electronics": [
        "📱 {product_name} 📱\n\n🔥 Tech lover တွေအတွက် !\n\n📋 Specs:\n• Original product\n• Warranty ပါ\n• Quality guaranteed\n\n💰 Price: {price}\n📩 DM for more info\n\n#TechMyanmar #Electronics #Gadgets #OnlineShop #{product_tag}",
        "⚡ {product_name} ⚡\n\nBest price + Best quality!\n\n✅ Original\n✅ Warranty\n✅ Free delivery\n\n💰 {price}\n📩 Order now - DM\n\n#Electronics #TechDeals #MyanmarTech #{product_tag}",
    ],
    "accessories": [
        "💍 {product_name} 💍\n\n✨ Style ကို complete ဖြစ်စေမယ့် accessories!\n\n🌟 Premium quality\n🎁 Gift wrapping available\n📦 Careful packaging\n\n💰 {price}\n📩 DM to order\n\n#Accessories #JewelryMyanmar #Fashion #{product_tag}",
        "🌟 {product_name} 🌟\n\nLook ကို upgrade လုပ်ပေးမယ့် item! 😍\n\n✅ High quality\n✅ Affordable price\n✅ Trendy design\n\n💰 {price}\n📩 Order: DM now\n\n#TrendyAccessories #StyleUpgrade #OnlineShopping #{product_tag}",
    ],
    "health": [
        "💊 {product_name} 💊\n\n💪 ကျန်းမာရေး ဂရုစိုက်ချင်သူတွေအတွက်!\n\n✅ Original product\n✅ Certified\n✅ Safe & effective\n\n💰 {price}\n📩 DM for details\n\n#HealthMyanmar #Fitness #Wellness #{product_tag}",
    ],
    "home": [
        "🏠 {product_name} 🏠\n\n🌟 အိမ်ကို လှပစေမယ့် item!\n\n✅ Durable\n✅ Modern design\n✅ Affordable\n\n💰 {price}\n🚚 Delivery available\n📩 DM to order\n\n#HomeLiving #HomeDecor #InteriorMyanmar #{product_tag}",
    ],
    "baby": [
        "👶 {product_name} 👶\n\n💕 ကလေးအတွက် အကောင်းဆုံး!\n\n✅ Safe materials\n✅ High quality\n✅ Mom-approved\n\n💰 {price}\n📩 DM to order\n\n#BabyProducts #MomLife #KidsMyanmar #{product_tag}",
    ],
    "shoes": [
        "👟 {product_name} 👟\n\n🔥 Comfortable & Stylish!\n\n✅ Original\n✅ Size စုံ\n✅ Quality ကောင်း\n\n💰 {price}\n📩 DM with your size\n\n#ShoesMyanmar #Sneakers #Fashion #{product_tag}",
    ],
    "bags": [
        "👜 {product_name} 👜\n\n✨ Elegant & Practical!\n\n✅ Premium material\n✅ Spacious\n✅ Trendy design\n\n💰 {price}\n📩 DM to order\n\n#BagsMyanmar #HandBag #Fashion #{product_tag}",
    ],
}

# Facebook Post Templates
FACEBOOK_TEMPLATES = {
    "fashion": [
        "✨✨✨ {product_name} ✨✨✨\n\n━━━━━━━━━━━━━━━━━━━\n\n👗 အဝတ်အစား အသစ်တွေ ရောက်ပါပြီ!\n\n🌟 Features:\n• Quality fabric\n• Comfortable fit\n• Trendy design\n• Size: S / M / L / XL\n\n💰 Price: {price}\n\n━━━━━━━━━━━━━━━━━━━\n\n🚚 Delivery: Yangon 1-2 ရက် / Other cities 3-5 ရက်\n💳 Payment: KBZ Pay / Wave / CB Pay / COD\n\n📩 Order ရန် - Comment/DM/Inbox\n📞 Phone: [ဖုန်းနံပါတ်]\n\n#Fashion #OnlineShopMyanmar #ရောင်းမယ် #{product_tag}",
        "🛍️ 𝗡𝗘𝗪 𝗔𝗥𝗥𝗜𝗩𝗔𝗟 🛍️\n\n{product_name}\n\n━━━━━━━━━━━━━━━━━━━\n\n😍 ယခု trend ဖြစ်နေတဲ့ style!\n\n✅ Premium quality\n✅ ဈေးသင့်\n✅ Size စုံ ရနိုင်\n\n💰 {price}\n\n━━━━━━━━━━━━━━━━━━━\n\n📦 Order Process:\n1️⃣ Screenshot ရိုက်ပါ\n2️⃣ DM/Inbox ပို့ပါ\n3️⃣ Address + Phone ပေးပါ\n4️⃣ Payment ချပါ\n5️⃣ Delivery စောင့်ပါ\n\n📩 DM NOW!\n\n#{product_tag} #FashionMyanmar #OnlineShopping",
    ],
    "beauty": [
        "💄💄💄 {product_name} 💄💄💄\n\n━━━━━━━━━━━━━━━━━━━\n\n🌸 အလှအပ ကို ဂရုစိုက်ချင်သူတွေအတွက်!\n\n📋 Product Info:\n• 100% Original\n• Expiry date: [date]\n• Suitable for all skin types\n\n💰 Price: {price}\n\n━━━━━━━━━━━━━━━━━━━\n\n⭐ Customer Reviews:\n\"သုံးကြည့်ပြီး အရမ်းကြိုက်တယ်\" - Customer A\n\"Results ကောင်းတယ်\" - Customer B\n\n📩 Order: DM/Inbox\n🚚 Delivery: Nationwide\n\n#Beauty #Skincare #MyanmarBeauty #{product_tag}",
    ],
    "food": [
        "🍜🍜🍜 {product_name} 🍜🍜🍜\n\n━━━━━━━━━━━━━━━━━━━\n\n😋 အရသာ ထူးခြားတဲ့ homemade!\n\n🌟 Features:\n• Fresh ingredients\n• No preservatives\n• Homemade with love\n\n💰 Price: {price}\n\n━━━━━━━━━━━━━━━━━━━\n\n🚚 Delivery:\n• Yangon: Same day / Next day\n• Other: 2-3 days (icy pack)\n\n📩 Order: DM/Comment\n📞 Viber/Ph: [ဖုန်းနံပါတ်]\n\n#FoodMyanmar #Homemade #YangonFood #{product_tag}",
    ],
    "electronics": [
        "📱📱📱 {product_name} 📱📱📱\n\n━━━━━━━━━━━━━━━━━━━\n\n⚡ Tech lover တွေအတွက်!\n\n📋 Specifications:\n• [Spec 1]\n• [Spec 2]\n• [Spec 3]\n• Warranty: [period]\n\n💰 Price: {price}\n\n━━━━━━━━━━━━━━━━━━━\n\n✅ Why choose us?\n• Original products only\n• Warranty ပါ\n• After-sales service\n• Best price guarantee\n\n📩 Inbox for more details\n📞 Phone: [ဖုန်းနံပါတ်]\n\n#Electronics #TechMyanmar #Gadgets #{product_tag}",
    ],
    "accessories": [
        "💍✨ {product_name} ✨💍\n\n━━━━━━━━━━━━━━━━━━━\n\n🌟 Style ကို complete ဖြစ်စေမယ့် accessories!\n\n• Premium quality\n• Elegant design\n• Gift wrapping available\n\n💰 Price: {price}\n\n━━━━━━━━━━━━━━━━━━━\n\n🎁 Special: 2 ခု ယူရင် 10% OFF\n\n📩 Order: DM/Inbox\n🚚 Delivery: Nationwide\n\n#Accessories #Fashion #OnlineShop #{product_tag}",
    ],
    "health": [
        "💊💪 {product_name} 💪💊\n\n━━━━━━━━━━━━━━━━━━━\n\n🌿 ကျန်းမာရေး ဂရုစိုက်ချင်သူတွေအတွက်!\n\n✅ Certified & Original\n✅ Safe to use\n✅ Proven results\n\n💰 Price: {price}\n\n━━━━━━━━━━━━━━━━━━━\n\n📩 DM for consultation\n🚚 Discreet packaging\n\n#Health #Wellness #MyanmarHealth #{product_tag}",
    ],
    "home": [
        "🏠✨ {product_name} ✨🏠\n\n━━━━━━━━━━━━━━━━━━━\n\n🌟 အိမ်ကို လှပ သပ်ရပ်စေမယ့် item!\n\n• Modern design\n• Durable material\n• Easy to use/install\n\n💰 Price: {price}\n\n━━━━━━━━━━━━━━━━━━━\n\n📩 Order: DM/Inbox\n🚚 Delivery available\n\n#HomeLiving #HomeDecor #InteriorDesign #{product_tag}",
    ],
    "baby": [
        "👶💕 {product_name} 💕👶\n\n━━━━━━━━━━━━━━━━━━━\n\n🌟 ကလေးအတွက် အကောင်းဆုံးကို ပေးချင်တဲ့ မိဘများအတွက်!\n\n✅ Safe & non-toxic\n✅ High quality materials\n✅ Age appropriate\n\n💰 Price: {price}\n\n━━━━━━━━━━━━━━━━━━━\n\n📩 Order: DM/Inbox\n🚚 Careful packaging & delivery\n\n#BabyProducts #ParentingMyanmar #Kids #{product_tag}",
    ],
    "shoes": [
        "👟🔥 {product_name} 🔥👟\n\n━━━━━━━━━━━━━━━━━━━\n\n✅ Comfortable\n✅ Durable\n✅ Stylish design\n✅ Size: 36-44\n\n💰 Price: {price}\n\n━━━━━━━━━━━━━━━━━━━\n\n📩 DM with your size!\n🚚 Delivery: Nationwide\n\n#Shoes #Sneakers #FashionMyanmar #{product_tag}",
    ],
    "bags": [
        "👜✨ {product_name} ✨👜\n\n━━━━━━━━━━━━━━━━━━━\n\n🌟 Elegant & Practical!\n\n• Premium material\n• Spacious compartments\n• Trendy design\n• Colors available: [colors]\n\n💰 Price: {price}\n\n━━━━━━━━━━━━━━━━━━━\n\n📩 Order: DM/Inbox\n🚚 Delivery: Nationwide\n\n#Bags #Fashion #OnlineShopMM #{product_tag}",
    ],
}

# Promo/Sale Templates
PROMO_TEMPLATES = [
    "🔥🔥🔥 𝗦𝗔𝗟𝗘 🔥🔥🔥\n\n{product_name}\n\n❌ ဈေးဟောင်း: {old_price}\n✅ ဈေးအသစ်: {new_price}\n💥 {discount}% OFF!\n\n⏰ Limited time only!\n📩 DM to grab yours!\n\n#{product_tag} #Sale #Promotion #OnlineShopping",
    "⚡ 𝗙𝗟𝗔𝗦𝗛 𝗦𝗔𝗟𝗘 ⚡\n\n{product_name}\n\n🏷️ Original: {old_price}\n🔥 Now: {new_price}\n💰 Save: {discount}%\n\n📦 Stock limited!\n📩 First come, first served!\n\n#{product_tag} #FlashSale #Deal #ဈေးချ",
    "🎉 𝗦𝗣𝗘𝗖𝗜𝗔𝗟 𝗢𝗙𝗙𝗘𝗥 🎉\n\n{product_name}\n\n💰 {old_price} → {new_price}\n🎁 {discount}% OFF + Free Gift!\n\n⏰ ဒီ offer ကြာမှာ မဟုတ်ပါ!\n📩 မြန်မြန် DM ပေးပါ!\n\n#{product_tag} #SpecialOffer #Discount #ရောင်းမယ်",
]

# Product Description Templates
DESCRIPTION_TEMPLATES = [
    "📝 𝗣𝗿𝗼𝗱𝘂𝗰𝘁 𝗗𝗲𝘀𝗰𝗿𝗶𝗽𝘁𝗶𝗼𝗻\n\n🏷️ Product: {product_name}\n📂 Category: {category}\n💰 Price: {price}\n\n📋 Description:\n{description}\n\n✅ Why Choose This?\n• Quality guaranteed\n• Best price\n• Fast delivery\n• Good customer service\n\n📩 Order: DM/Inbox\n🚚 Delivery: Nationwide",
]

# ==================== KEYBOARD HELPERS ====================

def get_main_menu_keyboard():
    keyboard = [
        [InlineKeyboardButton("📝 TikTok Post ရေးမယ်", callback_data='write_tiktok')],
        [InlineKeyboardButton("📘 Facebook Post ရေးမယ်", callback_data='write_facebook')],
        [InlineKeyboardButton("🔥 Promo/Sale Post", callback_data='write_promo')],
        [InlineKeyboardButton("📋 Product Description", callback_data='write_description')],
        [InlineKeyboardButton("💡 Caption Ideas", callback_data='caption_ideas')],
        [InlineKeyboardButton("# Hashtag Generator", callback_data='hashtag_gen')],
        [InlineKeyboardButton("❓ အသုံးပြုနည်း", callback_data='help')],
    ]
    return InlineKeyboardMarkup(keyboard)

def get_category_keyboard(prefix):
    keyboard = []
    items = list(CATEGORIES.items())
    for i in range(0, len(items), 2):
        row = []
        key, name = items[i]
        row.append(InlineKeyboardButton(name, callback_data=f'{prefix}_{key}'))
        if i + 1 < len(items):
            key2, name2 = items[i+1]
            row.append(InlineKeyboardButton(name2, callback_data=f'{prefix}_{key2}'))
        keyboard.append(row)
    keyboard.append([InlineKeyboardButton("🏠 Main Menu", callback_data='go_home')])
    return InlineKeyboardMarkup(keyboard)

def get_back_home_keyboard():
    keyboard = [
        [InlineKeyboardButton("🔄 နောက်တစ်ခု ထပ်ရေးမယ်", callback_data='go_home')],
    ]
    return InlineKeyboardMarkup(keyboard)

def get_regenerate_keyboard(callback_prefix, category):
    keyboard = [
        [InlineKeyboardButton("🔄 တစ်ခြား version ရေးမယ်", callback_data=f'regen_{callback_prefix}_{category}')],
        [InlineKeyboardButton("🏠 Main Menu", callback_data='go_home')],
    ]
    return InlineKeyboardMarkup(keyboard)


# ==================== COMMAND HANDLERS ====================

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    welcome_text = (
        "🛍️ **Content Post Generator Bot** 🛍️\n\n"
        "Online အရောင်းသမားတွေအတွက် TikTok နဲ့ Facebook\n"
        "အရောင်း Post စာတွေကို Auto ရေးပေးပါမယ်!\n\n"
        "📝 Features:\n"
        "• TikTok Caption + Hashtag\n"
        "• Facebook Sales Post\n"
        "• Promo/Sale Post\n"
        "• Product Description\n"
        "• Hashtag Generator\n\n"
        "👇 အောက်က Menu ကို နှိပ်ပါ"
    )
    await update.message.reply_text(
        welcome_text,
        reply_markup=get_main_menu_keyboard(),
        parse_mode='Markdown'
    )

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    help_text = (
        "📖 **Bot အသုံးပြုနည်း**\n\n"
        "1️⃣ Menu ကနေ Post အမျိုးအစား ရွေးပါ\n"
        "   • TikTok Post\n"
        "   • Facebook Post\n"
        "   • Promo/Sale Post\n"
        "   • Product Description\n\n"
        "2️⃣ ပစ္စည်း Category ရွေးပါ\n\n"
        "3️⃣ Bot က ပစ္စည်းအမည် မေးပါမယ်\n\n"
        "4️⃣ ပစ္စည်းအမည် နဲ့ ဈေးနှုန်း ရိုက်ထည့်ပါ\n\n"
        "5️⃣ Post စာ auto ထွက်လာပါမယ်!\n\n"
        "💡 Copy ကူးပြီး TikTok/Facebook မှာ paste လုပ်ရုံပါပဲ!\n\n"
        "━━━━━━━━━━━━━━━━━━━\n"
        "Commands:\n"
        "/start - Main Menu\n"
        "/help - အသုံးပြုနည်း\n"
        "/tiktok - TikTok post ရေးမယ်\n"
        "/facebook - Facebook post ရေးမယ်\n"
        "/promo - Promo post ရေးမယ்\n"
    )
    await update.message.reply_text(help_text, parse_mode='Markdown', reply_markup=get_main_menu_keyboard())


# ==================== CALLBACK HANDLER ====================

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data

    if data == 'go_home':
        welcome_text = (
            "🛍️ **Content Post Generator Bot** 🛍️\n\n"
            "ဘာ Post ရေးချင်ပါသလဲ? 👇"
        )
        await query.edit_message_text(
            welcome_text,
            reply_markup=get_main_menu_keyboard(),
            parse_mode='Markdown'
        )
    
    elif data == 'write_tiktok':
        await query.edit_message_text(
            "📝 **TikTok Post ရေးမယ်**\n\nပစ္စည်း Category ရွေးပါ:",
            reply_markup=get_category_keyboard('tiktok'),
            parse_mode='Markdown'
        )
    
    elif data == 'write_facebook':
        await query.edit_message_text(
            "📘 **Facebook Post ရေးမယ်**\n\nပစ္စည်း Category ရွေးပါ:",
            reply_markup=get_category_keyboard('facebook'),
            parse_mode='Markdown'
        )
    
    elif data == 'write_promo':
        await query.edit_message_text(
            "🔥 **Promo/Sale Post ရေးမယ်**\n\n"
            "ပစ္စည်းအချက်အလက် ရိုက်ထည့်ပါ:\n\n"
            "Format:\n"
            "ပစ္စည်းအမည်\n"
            "ဈေးဟောင်း\n"
            "ဈေးအသစ်\n\n"
            "ဥပမာ:\n"
            "`Korean Dress\n25000\n18000`",
            parse_mode='Markdown',
            reply_markup=get_back_home_keyboard()
        )
        context.user_data['action'] = 'promo'
    
    elif data == 'write_description':
        await query.edit_message_text(
            "📋 **Product Description ရေးမယ်**\n\nပစ္စည်း Category ရွေးပါ:",
            reply_markup=get_category_keyboard('desc'),
            parse_mode='Markdown'
        )
    
    elif data == 'caption_ideas':
        ideas = (
            "💡 **Caption Ideas & Tips**\n\n"
            "━━━━━━━━━━━━━━━━━━━\n\n"
            "🔥 **Attention Grabbers:**\n"
            "• \"ဒါကို မသိသေးရင် နောက်ကျပါပြီ!\"\n"
            "• \"ဒီ item ကြောင့် order တွေ ရပ်မနေတော့ဘူး!\"\n"
            "• \"ဈေးချတာ ယခုပဲ! Limited time!\"\n"
            "• \"Customer တွေ ထပ်မှာနေတဲ့ best seller!\"\n\n"
            "📝 **CTA (Call to Action):**\n"
            "• \"DM ပေးပါ\"\n"
            "• \"Comment မှာ 'လိုချင်' လို့ ရိုက်ပါ\"\n"
            "• \"Bio link ကနေ order ပေးပါ\"\n"
            "• \"Screenshot ရိုက်ပြီး inbox ပေးပါ\"\n\n"
            "⏰ **Urgency:**\n"
            "• \"Stock 5 ခုပဲ ကျန်တော့တယ်!\"\n"
            "• \"ဒီ offer ဒီအပတ်ပဲ!\"\n"
            "• \"First 10 orders - free delivery!\"\n\n"
            "🎯 **Engagement:**\n"
            "• \"ဘယ် color ကြိုက်လဲ? Comment ပေးပါ\"\n"
            "• \"သူငယ်ချင်းကို tag လုပ်ပေးပါ\"\n"
            "• \"Save ထားပြီး နောက်မှ ပြန်ကြည့်ပါ\"\n"
        )
        await query.edit_message_text(ideas, parse_mode='Markdown', reply_markup=get_back_home_keyboard())
    
    elif data == 'hashtag_gen':
        await query.edit_message_text(
            "# **Hashtag Generator**\n\n"
            "ပစ္စည်း Category ရွေးပါ:\n"
            "(Category ရွေးရင် related hashtags ထွက်ပါမယ်)",
            reply_markup=get_category_keyboard('hashtag'),
            parse_mode='Markdown'
        )
    
    elif data == 'help':
        help_text = (
            "📖 **Bot အသုံးပြုနည်း**\n\n"
            "1️⃣ Post အမျိုးအစား ရွေးပါ\n"
            "2️⃣ ပစ္စည်း Category ရွေးပါ\n"
            "3️⃣ ပစ္စည်းအမည် + ဈေး ရိုက်ထည့်ပါ\n"
            "4️⃣ Post စာ auto ထွက်လာပါမယ်!\n\n"
            "💡 Copy ကူးပြီး paste လုပ်ရုံပါပဲ!"
        )
        await query.edit_message_text(help_text, parse_mode='Markdown', reply_markup=get_main_menu_keyboard())
    
    # Category selections
    elif data.startswith('tiktok_'):
        category = data.replace('tiktok_', '')
        context.user_data['platform'] = 'tiktok'
        context.user_data['category'] = category
        context.user_data['action'] = 'get_product_info'
        cat_name = CATEGORIES.get(category, category)
        await query.edit_message_text(
            f"📝 **TikTok Post - {cat_name}**\n\n"
            f"ပစ္စည်းအမည် နဲ့ ဈေးနှုန်း ရိုက်ထည့်ပါ:\n\n"
            f"Format: `ပစ္စည်းအမည်, ဈေး`\n\n"
            f"ဥပမာ: `Korean Summer Dress, 25000Ks`",
            parse_mode='Markdown',
            reply_markup=get_back_home_keyboard()
        )
    
    elif data.startswith('facebook_'):
        category = data.replace('facebook_', '')
        context.user_data['platform'] = 'facebook'
        context.user_data['category'] = category
        context.user_data['action'] = 'get_product_info'
        cat_name = CATEGORIES.get(category, category)
        await query.edit_message_text(
            f"📘 **Facebook Post - {cat_name}**\n\n"
            f"ပစ္စည်းအမည် နဲ့ ဈေးနှုန်း ရိုက်ထည့်ပါ:\n\n"
            f"Format: `ပစ္စည်းအမည်, ဈေး`\n\n"
            f"ဥပမာ: `Korean Summer Dress, 25000Ks`",
            parse_mode='Markdown',
            reply_markup=get_back_home_keyboard()
        )
    
    elif data.startswith('desc_'):
        category = data.replace('desc_', '')
        context.user_data['platform'] = 'description'
        context.user_data['category'] = category
        context.user_data['action'] = 'get_desc_info'
        cat_name = CATEGORIES.get(category, category)
        await query.edit_message_text(
            f"📋 **Product Description - {cat_name}**\n\n"
            f"ပစ္စည်းအချက်အလက် ရိုက်ထည့်ပါ:\n\n"
            f"Format:\n`ပစ္စည်းအမည်, ဈေး, အကြောင်းအရာ`\n\n"
            f"ဥပမာ:\n`Korean Dress, 25000Ks, Cotton material soft and comfortable size S-XL`",
            parse_mode='Markdown',
            reply_markup=get_back_home_keyboard()
        )
    
    elif data.startswith('hashtag_'):
        category = data.replace('hashtag_', '')
        hashtags = generate_hashtags(category)
        cat_name = CATEGORIES.get(category, category)
        await query.edit_message_text(
            f"# **Hashtags - {cat_name}**\n\n"
            f"📋 Copy ကူးပြီး post မှာ paste လုပ်ပါ:\n\n"
            f"**TikTok Hashtags:**\n{hashtags['tiktok']}\n\n"
            f"**Facebook Hashtags:**\n{hashtags['facebook']}",
            parse_mode='Markdown',
            reply_markup=get_back_home_keyboard()
        )
    
    elif data.startswith('regen_'):
        parts = data.split('_', 2)
        if len(parts) >= 3:
            platform = parts[1]
            category = parts[2]
            context.user_data['platform'] = platform
            context.user_data['category'] = category
            context.user_data['action'] = 'get_product_info'
            await query.edit_message_text(
                f"🔄 ပစ္စည်းအမည် နဲ့ ဈေးနှုန်း ထပ်ရိုက်ပါ:\n\n"
                f"Format: `ပစ္စည်းအမည်, ဈေး`",
                parse_mode='Markdown',
                reply_markup=get_back_home_keyboard()
            )


# ==================== MESSAGE HANDLER ====================

async def message_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.strip()
    action = context.user_data.get('action')
    
    if action == 'get_product_info':
        await handle_product_info(update, context, text)
    elif action == 'promo':
        await handle_promo_info(update, context, text)
    elif action == 'get_desc_info':
        await handle_desc_info(update, context, text)
    else:
        # Default - show menu
        await update.message.reply_text(
            "🛍️ ဘာ Post ရေးချင်ပါသလဲ? Menu ကနေ ရွေးပါ 👇",
            reply_markup=get_main_menu_keyboard()
        )


async def handle_product_info(update, context, text):
    """Handle product name and price input"""
    platform = context.user_data.get('platform', 'tiktok')
    category = context.user_data.get('category', 'fashion')
    
    # Parse input
    parts = text.split(',')
    if len(parts) >= 2:
        product_name = parts[0].strip()
        price = parts[1].strip()
    else:
        product_name = text
        price = "[ဈေးနှုန်း]"
    
    # Generate product tag
    product_tag = product_name.replace(' ', '').replace('-', '')[:15]
    
    # Select template
    if platform == 'tiktok':
        templates = TIKTOK_TEMPLATES.get(category, TIKTOK_TEMPLATES['fashion'])
    else:
        templates = FACEBOOK_TEMPLATES.get(category, FACEBOOK_TEMPLATES['fashion'])
    
    template = random.choice(templates)
    
    # Fill template
    post = template.format(
        product_name=product_name,
        price=price,
        product_tag=product_tag
    )
    
    platform_name = "TikTok" if platform == 'tiktok' else "Facebook"
    header = f"{'📝' if platform == 'tiktok' else '📘'} **{platform_name} Post Ready!**\n\n━━━━━━━━━━━━━━━━━━━\n\n"
    footer = "\n\n━━━━━━━━━━━━━━━━━━━\n\n✅ Copy ကူးပြီး {platform} မှာ paste လုပ်ပါ!".format(platform=platform_name)
    
    await update.message.reply_text(
        header + post + footer,
        reply_markup=get_regenerate_keyboard(platform, category),
        parse_mode='Markdown'
    )
    context.user_data['action'] = None


async def handle_promo_info(update, context, text):
    """Handle promo post input"""
    lines = text.split('\n')
    
    if len(lines) >= 3:
        product_name = lines[0].strip()
        old_price = lines[1].strip()
        new_price = lines[2].strip()
    elif ',' in text:
        parts = text.split(',')
        product_name = parts[0].strip() if len(parts) > 0 else "Product"
        old_price = parts[1].strip() if len(parts) > 1 else "30000Ks"
        new_price = parts[2].strip() if len(parts) > 2 else "20000Ks"
    else:
        product_name = text
        old_price = "[ဈေးဟောင်း]"
        new_price = "[ဈေးအသစ်]"
    
    # Calculate discount
    try:
        old_num = int(''.join(filter(str.isdigit, old_price)))
        new_num = int(''.join(filter(str.isdigit, new_price)))
        discount = int((old_num - new_num) / old_num * 100)
    except:
        discount = 20
    
    product_tag = product_name.replace(' ', '').replace('-', '')[:15]
    
    template = random.choice(PROMO_TEMPLATES)
    post = template.format(
        product_name=product_name,
        old_price=old_price,
        new_price=new_price,
        discount=discount,
        product_tag=product_tag
    )
    
    header = "🔥 **Promo Post Ready!**\n\n━━━━━━━━━━━━━━━━━━━\n\n"
    footer = "\n\n━━━━━━━━━━━━━━━━━━━\n\n✅ Copy ကူးပြီး post လုပ်ပါ!"
    
    await update.message.reply_text(
        header + post + footer,
        reply_markup=get_back_home_keyboard(),
        parse_mode='Markdown'
    )
    context.user_data['action'] = None


async def handle_desc_info(update, context, text):
    """Handle product description input"""
    category = context.user_data.get('category', 'fashion')
    cat_name = CATEGORIES.get(category, category)
    
    parts = text.split(',')
    product_name = parts[0].strip() if len(parts) > 0 else "Product"
    price = parts[1].strip() if len(parts) > 1 else "[ဈေးနှုန်း]"
    description = parts[2].strip() if len(parts) > 2 else "Premium quality product"
    
    template = random.choice(DESCRIPTION_TEMPLATES)
    post = template.format(
        product_name=product_name,
        category=cat_name,
        price=price,
        description=description
    )
    
    header = "📋 **Product Description Ready!**\n\n━━━━━━━━━━━━━━━━━━━\n\n"
    footer = "\n\n━━━━━━━━━━━━━━━━━━━\n\n✅ Copy ကူးပြီး post မှာ paste လုပ်ပါ!"
    
    await update.message.reply_text(
        header + post + footer,
        reply_markup=get_back_home_keyboard(),
        parse_mode='Markdown'
    )
    context.user_data['action'] = None


# ==================== HASHTAG GENERATOR ====================

def generate_hashtags(category):
    """Generate relevant hashtags for a category"""
    base_hashtags = {
        "fashion": {
            "tiktok": "#FashionMyanmar #OOTD #StyleMyanmar #OnlineShopping #FashionTok #TrendingFashion #ရောင်းမယ် #အဝတ်အစား #ဈေးဝယ် #FYP #Viral #MyanmarFashion #NewArrival #ShopNow",
            "facebook": "#FashionMyanmar #OnlineShopMyanmar #ရောင်းမယ် #အဝတ်အစား #ဈေးဝယ် #YangonShopping #MyanmarOnlineShop #Fashion #Style #NewArrival #ShopOnline #Delivery"
        },
        "beauty": {
            "tiktok": "#BeautyMyanmar #Skincare #Makeup #BeautyTok #SkincareRoutine #MakeupTutorial #အလှကုန် #GlowUp #BeautyTips #FYP #Viral #MyanmarBeauty #KBeauty",
            "facebook": "#BeautyMyanmar #Skincare #Makeup #အလှကုန် #MyanmarBeauty #OnlineShop #OriginalProducts #BeautyShop #SkincareMyanmar #CosmeticsMyanmar"
        },
        "food": {
            "tiktok": "#FoodMyanmar #FoodTok #Homemade #YangonFood #MyanmarFood #FoodDelivery #Foodie #အစားအသောက် #Delicious #FYP #Viral #CookingMyanmar",
            "facebook": "#FoodMyanmar #YangonFood #FoodDelivery #Homemade #အစားအသောက် #MyanmarFood #FreshFood #OrderNow #FoodieMyanmar"
        },
        "electronics": {
            "tiktok": "#TechMyanmar #Electronics #Gadgets #TechTok #SmartPhone #Accessories #FYP #Viral #TechReview #MyanmarTech #PhoneMyanmar",
            "facebook": "#TechMyanmar #Electronics #Gadgets #SmartPhone #MyanmarTech #OnlineShop #OriginalProducts #Warranty #TechDeals"
        },
        "accessories": {
            "tiktok": "#AccessoriesMyanmar #Jewelry #Fashion #FashionTok #Earrings #Necklace #Bracelet #FYP #Viral #TrendyAccessories #StyleMyanmar",
            "facebook": "#AccessoriesMyanmar #Jewelry #Fashion #OnlineShop #Earrings #Necklace #GiftIdeas #MyanmarFashion #Accessories"
        },
        "health": {
            "tiktok": "#HealthMyanmar #Fitness #Wellness #HealthTok #Supplement #HealthyLifestyle #FYP #Viral #MyanmarHealth #FitnessMyanmar",
            "facebook": "#HealthMyanmar #Fitness #Wellness #Supplement #HealthyLifestyle #MyanmarHealth #OnlineShop #OriginalProducts"
        },
        "home": {
            "tiktok": "#HomeLiving #HomeDecor #Interior #HomeTok #RoomDecor #Organization #FYP #Viral #MyanmarHome #HomeDesign",
            "facebook": "#HomeLiving #HomeDecor #Interior #MyanmarHome #OnlineShop #HomeDesign #Furniture #Organization"
        },
        "baby": {
            "tiktok": "#BabyProducts #MomLife #ParentingMyanmar #BabyTok #KidsMyanmar #MomMyanmar #FYP #Viral #BabyShop #Parenting",
            "facebook": "#BabyProducts #MomLife #ParentingMyanmar #KidsMyanmar #BabyShop #MomMyanmar #OnlineShop #SafeProducts"
        },
        "shoes": {
            "tiktok": "#ShoesMyanmar #Sneakers #FashionTok #ShoeCollection #OOTD #FYP #Viral #MyanmarFashion #Footwear #ShoeLovers",
            "facebook": "#ShoesMyanmar #Sneakers #Footwear #OnlineShop #MyanmarFashion #OriginalShoes #ShoeShop #Fashion"
        },
        "bags": {
            "tiktok": "#BagsMyanmar #HandBag #FashionTok #BagCollection #LuxuryBags #FYP #Viral #MyanmarFashion #StyleMyanmar",
            "facebook": "#BagsMyanmar #HandBag #Fashion #OnlineShop #MyanmarFashion #BagShop #LuxuryBags #Accessories"
        },
    }
    
    return base_hashtags.get(category, base_hashtags['fashion'])


# ==================== MAIN ====================

if __name__ == '__main__':
    application = ApplicationBuilder().token(TOKEN).build()
    
    # Command handlers
    application.add_handler(CommandHandler('start', start))
    application.add_handler(CommandHandler('help', help_command))
    
    # Callback handler
    application.add_handler(CallbackQueryHandler(button_handler))
    
    # Message handler
    application.add_handler(MessageHandler(filters.TEXT & (~filters.COMMAND), message_handler))
    
    print("🛍️ Content Post Generator Bot is running...")
    application.run_polling()
