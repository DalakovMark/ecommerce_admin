from sqladmin import Admin, ModelView
from app.models import (
    UserAdmin, ProductAdmin, AddressAdmin,
    BasketAdmin, BasketLineAdmin, OrderAdmin, OrderLineAdmin,
)



def setup_admin(app, engine):
    admin = Admin(app, engine)
    admin.add_view(UserAdmin)
    admin.add_view(ProductAdmin)
    admin.add_view(AddressAdmin)
    admin.add_view(BasketAdmin)
    admin.add_view(BasketLineAdmin)
    admin.add_view(OrderAdmin)
    admin.add_view(OrderLineAdmin)
    return admin
