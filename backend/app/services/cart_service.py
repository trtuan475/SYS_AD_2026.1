from app.errors import AppError
from app.models import checkout_model as model

def get_cart(conn,user_id): return model.cart_detail(conn,user_id)
def add_item(conn,user_id,variant_id,quantity):
    try: model.add_cart_item(conn,user_id,variant_id,quantity)
    except ValueError as e:
        if str(e)=='OUT_OF_STOCK': raise AppError(409,'OUT_OF_STOCK','Số lượng yêu cầu vượt quá tồn kho')
        raise AppError(404,'NOT_FOUND','Biến thể không tồn tại hoặc đã ngừng kinh doanh')
    return model.cart_detail(conn,user_id)
def update_item(conn,user_id,item_id,quantity):
    try: model.update_cart_item(conn,user_id,item_id,quantity)
    except LookupError: raise AppError(404,'NOT_FOUND','Không tìm thấy sản phẩm trong giỏ hàng')
    except ValueError: raise AppError(409,'OUT_OF_STOCK','Số lượng yêu cầu vượt quá tồn kho')
    return model.cart_detail(conn,user_id)
def remove_item(conn,user_id,item_id): return update_item(conn,user_id,item_id,0)
