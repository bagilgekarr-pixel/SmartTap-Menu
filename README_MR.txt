SMARTTAP MENU – HOTEL ORDER PROJECT
====================================

आवश्यक:
1. Python 3.10+
2. Node.js LTS
3. VS Code

PROJECT FOLDER:
Hotel_Order_Project/
  backend/
    app.py
    requirements.txt
  frontend/
    package.json
    index.html
    src/
      main.jsx
      App.jsx
      style.css

BACKEND सुरू करण्यासाठी:
1. VS Code मध्ये Hotel_Order_Project folder उघडा.
2. Terminal उघडा.
3. खालील commands एकेक करून चालवा:
   cd backend
   python -m venv venv
   venv\Scripts\activate
   pip install -r requirements.txt
   python app.py
4. हा terminal चालू ठेवा.

FRONTEND सुरू करण्यासाठी:
1. VS Code मध्ये Terminal > New Terminal निवडा.
2. Project root मध्ये असल्याची खात्री करा. नसेल तर:
   cd .. 
   cd frontend
3. Commands:
   npm install
   npm run dev
4. Terminal मध्ये दिलेली localhost URL browser मध्ये उघडा.

TEST:
- Customer tab मधून food add करा.
- Mobile number टाका आणि Get Demo OTP दाबा.
- स्क्रीनवर आलेला OTP टाकून Verify करा.
- Order type निवडा: Dine-In / Home Delivery / Takeaway.
- Home Delivery साठी address आवश्यक.
- Place Order करा.
- Owner tab मध्ये Approve करा.
- Kitchen tab मध्ये Preparing / Ready / Served करा.
- Delivery tab मधून Home Delivery / Takeaway पूर्ण करा.

DEMO OTP:
OTP स्क्रीनवर दाखवला जातो. हा फक्त local college demo साठी आहे.
खऱ्या ग्राहकांसाठी SMS OTP provider जोडणे आवश्यक आहे.

IMPORTANT:
- हा शैक्षणिक prototype आहे; production-ready नाही.
- Owner dashboard ला सध्या demo login/PIN नाही. Real deployment आधी authentication,
  permissions, OTP SMS provider, rate limiting, HTTPS, payment gateway आणि backups जोडा.
- QR/NFC table token आणि active table-session validation या starter version मध्ये नाहीत.
  Dine-In मध्ये table number demo input आहे.
- Online payment नाही; payment method सध्या Cash आहे.
- Delivery boy dashboard हा demo status screen आहे.
