""" 
    Dựa trên yêu cầu nghiệp vụ và mã nguồn Legacy, các test case như sau:
    STT: 1
        Dữ liệu gửi lên: PUT /orders/999/status, Body: {"status":"SHIPPING"}
        Kết quả hiện tại (Mã HTTP + Body): HTTP 200 OK, {"statusCode":200,"message":"Cập nhật thành công","data":null}	
        Kết quả đúng mong muốn: HTTP 404 Not Found, {"detail":"Order not found"}	
        Lỗi phát hiện: API không trả về lỗi 404 Not Found khi order_id không tồn tại. Chỉ print("Order not found!") rồi vẫn tiếp tục thực thi và trả về 200 OK.
    STT: 2
        Dữ liệu gửi lên: PUT /orders/1/status, Body: {"status":"TRONG_SANG"}
        Kết quả hiện tại (Mã HTTP + Body): HTTP 200 OK, {"error":"Trạng thái không hợp lệ"}
        Kết quả đúng mong muốn: HTTP 400 Bad Request (hoặc 422 Unprocessable Entity nếu dùng Pydantic Enum), {"detail":"Trạng thái không hợp lệ"}	
        Lỗi phát hiện: API trả sai mã HTTP. Dữ liệu không hợp lệ nhưng vẫn trả về 200 OK, khiến client hiểu nhầm yêu cầu thành công. Không sử dụng HTTPException để dừng luồng xử lý.		
"""

from enum import Enum

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI()

orders_db = [
    {"id": 1, "customer_name": "Nguyen Van A", "status": "PENDING"},
    {"id": 2, "customer_name": "Tran Thi B", "status": "SHIPPING"}
]

# Enum cho trạng thái hợp lệ
class OrderStatus(str, Enum):
    PENDING = "PENDING"
    SHIPPING = "SHIPPING"
    DELIVERED = "DELIVERED"

class StatusUpdate(BaseModel):
    status: OrderStatus

@app.get("/orders/{order_id}")
def get_order(order_id: int):
    order = next((o for o in orders_db if o["id"] == order_id), None)

    if not order:
        raise HTTPException(
            status_code=404,
            detail="Order not found"
        )

    return order

@app.put("/orders/{order_id}/status")
def update_order_status(order_id: int, data: StatusUpdate):
    order = next((o for o in orders_db if o["id"] == order_id), None)

    if not order:
        raise HTTPException(
            status_code=404,
            detail="Order not found"
        )

    order["status"] = data.status

    return {
        "statusCode": 200,
        "message": "Cập nhật thành công",
        "data": order
    }