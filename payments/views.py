import razorpay
import qrcode
import qrcode.image.svg
from django.conf import settings
from rest_framework.response import Response
from rest_framework.views import APIView
from .serialisers import PlanSerializer
from .models import Plan
import os
from rest_framework.decorators import api_view

class CreateOrderAPI(APIView):
    def post(self, request):
        plan_id = request.data.get("plan_id")
        plan = Plan.objects.get(id=plan_id)

        client = razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))

        # 1️⃣ Create Razorpay Order
        order = client.order.create({
            "amount": plan.amount * 100,
            "currency": "INR",
            "payment_capture": 1
        })

        order_id = order["id"]

        # 2️⃣ Create Payment Link for this order
        link = client.payment_link.create({
            "amount": plan.amount * 100,
            "currency": "INR",
            "reference_id": order_id,
            "description": f"Payment for {plan.name}",
            "notify": {
                "sms": False,
                "email": False
            },
            "callback_url": "https://your-backend.com/payment/verify/",  
            "callback_method": "get"
        })

        payment_link_url = link["short_url"]  # ✔ real valid payment URL

        # 3️⃣ Generate QR for short_url
        qr_dir = "media/qr_codes/"
        os.makedirs(qr_dir, exist_ok=True)

        qr_path = f"{qr_dir}{order_id}.png"

        img = qrcode.make(payment_link_url)
        img.save(qr_path)

        qr_url = request.build_absolute_uri(f"/media/qr_codes/{order_id}.png")

        return Response({
            "order_id": order_id,
            "amount": plan.amount,
            "plan_name": plan.name,
            # "payment_url": payment_link_url,
            "qr_code_url": qr_url
        })






class VerifyPaymentAPI(APIView):
    def post(self, request):
        user = request.user
        order_id = request.data.get("order_id")
        payment_id = request.data.get("payment_id")
        signature = request.data.get("signature")

        client = razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))

        try:
            client.utility.verify_payment_signature({
                'razorpay_order_id': order_id,
                'razorpay_payment_id': payment_id,
                'razorpay_signature': signature
            })
        except:
            return Response({"success": False, "message": "Invalid Payment Signature"})

        # Payment successful → activate subscription
        user.userprofile.is_subscribed = True
        user.userprofile.save()

        return Response({"success": True, "message": "Subscription Activated!"})
@api_view(['POST'])
def create_plan(request):
    serializer = PlanSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data)
    return Response(serializer.errors, status=400)
@api_view(['GET'])
def list_plans(request):
    plans = Plan.objects.all()
    serializer = PlanSerializer(plans, many=True)
    return Response(serializer.data)
@api_view(['DELETE'])
def delete_plan(request, plan_id):
    try:
        plan = Plan.objects.get(id=plan_id)
        plan.delete()
        return Response({"message": "Plan deleted successfully"})
    except Plan.DoesNotExist:
        return Response({"error": "Plan not found"}, status=404)
