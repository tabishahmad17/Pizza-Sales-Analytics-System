import random
import datetime
from django.core.management.base import BaseCommand
from menu.models import PizzaType, Pizza, Review
from orders.models import Order, OrderDetail, Payment
from accounts.models import Profile, Address
from django.contrib.auth.models import User

class Command(BaseCommand):
    help = 'Seeds database with realistic PowerBI Pizza Sales dataset across full year 2026'

    def handle(self, *args, **kwargs):
        self.stdout.write(self.style.WARNING('Seeding PowerBI Pizza Sales Dataset...'))

        # Create Admin User if not existing
        admin_user, _ = User.objects.get_or_create(username='admin', defaults={'email': 'admin@pizzasales.com', 'is_staff': True, 'is_superuser': True})
        admin_user.set_password('admin123')
        admin_user.save()
        Profile.objects.get_or_create(user=admin_user, defaults={'loyalty_points': 500, 'phone': '+1 555-0100', 'address': '100 Admin HQ Way'})

        # 1. Clear Existing Data
        Review.objects.all().delete()
        Payment.objects.all().delete()
        Address.objects.all().delete()
        OrderDetail.objects.all().delete()
        Order.objects.all().delete()
        Pizza.objects.all().delete()
        PizzaType.objects.all().delete()

        # 2. Pizza Types Catalog Data
        pizza_types_data = [
            # Classic Category
            {
                'id': 'classic_dlx',
                'name': 'The Classic Deluxe Pizza',
                'category': 'Classic',
                'ingredients': 'Pepperoni, Mushrooms, Red Onions, Red Peppers, Bacon, Mozzarella Cheese',
                'desc': 'Our signature classic pie loaded with fresh veggies and savoury meats.',
                'image': 'https://images.unsplash.com/photo-1513104890138-7c749659a591?auto=format&fit=crop&w=800&q=80'
            },
            {
                'id': 'hawaiian',
                'name': 'The Hawaiian Pizza',
                'category': 'Classic',
                'ingredients': 'Sliced Ham, Pineapple, Mozzarella Cheese, Tomato Sauce',
                'desc': 'A tropical delight combining sweet juicy pineapple with savory ham.',
                'image': 'https://images.unsplash.com/photo-1565299624946-b28f40a0ae38?auto=format&fit=crop&w=800&q=80'
            },
            {
                'id': 'pep_mush',
                'name': 'Pepperoni & Mushroom',
                'category': 'Classic',
                'ingredients': 'Crispy Pepperoni, Fresh Mushrooms, Mozzarella Cheese, Oregano',
                'desc': 'Timeless combination of savory pepperoni and earthy mushrooms.',
                'image': 'https://images.unsplash.com/photo-1628840042765-356cda07504e?auto=format&fit=crop&w=800&q=80'
            },
            {
                'id': 'pepperoni',
                'name': 'The Pepperoni Pizza',
                'category': 'Classic',
                'ingredients': 'Double Pepperoni, Extra Mozzarella Cheese, Classic Marinara',
                'desc': 'America\'s favorite pizza with double portion of crispy sliced pepperoni.',
                'image': 'https://images.unsplash.com/photo-1534308983496-4fabb1a015ee?auto=format&fit=crop&w=800&q=80'
            },

            # Supreme Category
            {
                'id': 'super_sup',
                'name': 'The Super Supreme Pizza',
                'category': 'Supreme',
                'ingredients': 'Pepperoni, Ham, Italian Sausage, Beef, Black Olives, Green Peppers, Onions',
                'desc': 'The ultimate feast featuring 4 savory meats and 3 fresh garden veggies.',
                'image': 'https://images.unsplash.com/photo-1574071318508-1cdbab80d002?auto=format&fit=crop&w=800&q=80'
            },
            {
                'id': 'spicy_ital',
                'name': 'The Spicy Italian Pizza',
                'category': 'Supreme',
                'ingredients': 'Spicy Salami, Hot Italian Sausage, Jalapenos, Red Chili Flakes, Garlic Sauce',
                'desc': 'Fire up your taste buds with authentic spicy Italian meats and fresh jalapenos.',
                'image': 'https://images.unsplash.com/photo-1541745537411-b8046dc6d66c?auto=format&fit=crop&w=800&q=80'
            },
            {
                'id': 'bbq_meat',
                'name': 'The BBQ Meat Feast',
                'category': 'Supreme',
                'ingredients': 'Smoky BBQ Sauce, Grilled Beef, Meatballs, Bacon, Cheddar Cheese',
                'desc': 'Bold smoky BBQ base loaded with prime cut meats and melted cheddar.',
                'image': 'https://images.unsplash.com/photo-1590947132387-155cc02f3212?auto=format&fit=crop&w=800&q=80'
            },

            # Veggie Category
            {
                'id': 'margherita',
                'name': 'The Margherita Pizza',
                'category': 'Veggie',
                'ingredients': 'Fresh Basil, San Marzano Tomatoes, Extra Virgin Olive Oil, Fresh Mozzarella',
                'desc': 'Authentic Neapolitan Margherita pizza cooked to golden perfection.',
                'image': 'https://images.unsplash.com/photo-1604382354936-07c5d9983bd3?auto=format&fit=crop&w=800&q=80'
            },
            {
                'id': 'veggie_dlx',
                'name': 'The Veggie Deluxe Pizza',
                'category': 'Veggie',
                'ingredients': 'Spinach, Artichoke Hearts, Roasted Red Peppers, Feta Cheese, Black Olives',
                'desc': 'A vibrant garden veggie pizza packed with rich Mediterranean flavors.',
                'image': 'https://images.unsplash.com/photo-1571407970349-bc81e7e96d47?auto=format&fit=crop&w=800&q=80'
            },
            {
                'id': 'four_cheese',
                'name': 'The Four Cheese Pizza',
                'category': 'Veggie',
                'ingredients': 'Mozzarella, Gorgonzola, Parmesan, Fontina, Garlic Butter Crust',
                'desc': 'Decadent blend of four premium Italian cheeses melted to perfection.',
                'image': 'https://images.unsplash.com/photo-1513104890138-7c749659a591?auto=format&fit=crop&w=800&q=80'
            },

            # Chicken Category
            {
                'id': 'bbq_ckn',
                'name': 'The BBQ Chicken Pizza',
                'category': 'Chicken',
                'ingredients': 'Grilled Chicken Breast, BBQ Sauce, Red Onions, Cilantro, Smoked Gouda',
                'desc': 'Tender grilled chicken tossed in sweet barbecue sauce with crisp red onions.',
                'image': 'https://images.unsplash.com/photo-1565299624946-b28f40a0ae38?auto=format&fit=crop&w=800&q=80'
            },
            {
                'id': 'ckn_alfredo',
                'name': 'Chicken Alfredo Pizza',
                'category': 'Chicken',
                'ingredients': 'Creamy Alfredo Sauce, Grilled Chicken, Roasted Garlic, Spinach, Parmesan',
                'desc': 'Rich garlic alfredo sauce topped with juicy chicken and fresh spinach.',
                'image': 'https://images.unsplash.com/photo-1594007654729-407eedc4be65?auto=format&fit=crop&w=800&q=80'
            },
            {
                'id': 'thai_ckn',
                'name': 'Spicy Thai Chicken Pizza',
                'category': 'Chicken',
                'ingredients': 'Spicy Peanut Sauce, Chicken, Bean Sprouts, Carrots, Green Onions, Peanuts',
                'desc': 'Exotic Thai fusion pizza with a savory spicy peanut sauce base.',
                'image': 'https://images.unsplash.com/photo-1534308983496-4fabb1a015ee?auto=format&fit=crop&w=800&q=80'
            },
        ]

        created_pizza_types = []
        for pdata in pizza_types_data:
            pt = PizzaType.objects.create(
                pizza_type_id=pdata['id'],
                pizza_name=pdata['name'],
                pizza_category=pdata['category'],
                ingredients=pdata['ingredients'],
                description=pdata['desc'],
                image_url=pdata['image']
            )
            created_pizza_types.append(pt)

        # 3. Create Pizzas with 5 Sizes matching PowerBI Report (Regular, Medium, Large, X-Large, XX-Large)
        size_specs = [
            ('Regular', 0.8),
            ('Medium', 1.0),
            ('Large', 1.35),
            ('X-Large', 1.65),
            ('XX-Large', 2.0),
        ]

        base_prices = {
            'Classic': 14.50,
            'Supreme': 17.50,
            'Veggie': 15.00,
            'Chicken': 16.50
        }

        pizzas_by_cat_and_size = {}
        all_pizzas = []
        for pt in created_pizza_types:
            b_price = base_prices.get(pt.pizza_category, 15.00)
            for size_code, multiplier in size_specs:
                pid = f"{pt.pizza_type_id}_{size_code.lower().replace('-', '_')}"
                price = round(b_price * multiplier, 2)
                p = Pizza.objects.create(
                    pizza_id=pid,
                    pizza_type=pt,
                    size=size_code,
                    price=price
                )
                all_pizzas.append(p)
                pizzas_by_cat_and_size.setdefault((pt.pizza_category, size_code), []).append(p)

        self.stdout.write(self.style.SUCCESS(f'Created {len(created_pizza_types)} Pizza Types and {len(all_pizzas)} Pizza Variants.'))

        # Seed sample Customer Reviews
        review_comments = [
            "Absolute perfection! The crust was golden and crispy.",
            "Tasted fresh and authentic. Will definitely order again!",
            "Fast delivery and piping hot pizza!",
            "Great flavor combination and rich sauce.",
            "My family loved this pizza. 10/10 recommendation!"
        ]
        for pt in created_pizza_types:
            for _ in range(3):
                Review.objects.create(
                    user=admin_user,
                    pizza_type=pt,
                    rating=random.choice([4, 5, 5]),
                    review=random.choice(review_comments)
                )

        # 4. Generate Orders evenly distributed across all 12 Months and 7 Days
        sample_names = ['John Doe', 'Sarah Smith', 'Michael Jordan', 'Emily Davis', 'David Wilson', 
                        'Jessica Brown', 'Daniel Martinez', 'Sophia Anderson', 'James Taylor', 'Olivia Thomas']
        crusts = ['Hand Tossed', 'Pan Crust', 'Thin & Crispy', 'Cheese Burst']
        pmethods = ['Credit Card', 'Credit Card', 'PayPal', 'Cash on Delivery']

        order_counter = 10000

        # Targeted monthly distribution (Jan: 185, Feb: 168, Mar: 184, Apr: 180, May: 185, Jun: 177, Jul: 194, Aug: 184, Sep: 166, Oct: 165, Nov: 179, Dec: 168)
        monthly_targets = {
            1: 185, 2: 168, 3: 184, 4: 180, 5: 185, 6: 177,
            7: 194, 8: 184, 9: 166, 10: 165, 11: 179, 12: 168
        }

        # Size selection probability matching PowerBI report: Large 46%, Medium 30%, Regular 22%, X-Large 2%
        size_weights = (['Large']*46) + (['Medium']*30) + (['Regular']*22) + (['X-Large']*2)
        cat_weights = (['Classic']*27) + (['Supreme']*26) + (['Chicken']*24) + (['Veggie']*23)

        for month, target_count in monthly_targets.items():
            for _ in range(target_count):
                day = random.randint(1, 28)
                o_date = datetime.date(2026, month, day)

                # Hour weighting (peaks 12-14 and 18-21)
                hour = random.choice([11, 12, 12, 13, 13, 13, 14, 15, 16, 17, 18, 18, 19, 19, 19, 20, 20, 21, 22])
                minute = random.randint(0, 59)
                second = random.randint(0, 59)
                o_time = datetime.time(hour, minute, second)

                cust_name = random.choice(sample_names)
                order_counter += 1

                order = Order(
                    order_id=order_counter,
                    order_date=o_date,
                    order_time=o_time,
                    total_amount=0.00,
                    status='Completed',
                    customer_name=cust_name,
                    customer_email=f"{cust_name.lower().replace(' ', '.')}@example.com",
                    customer_phone="+1 555-0199",
                    delivery_address="742 Evergreen Terrace"
                )
                order.save()

                # Add 1 to 4 pizza items per order (avg ~2.3 pizzas per order)
                num_items = random.choices([1, 2, 3, 4], weights=[35, 45, 15, 5])[0]
                order_total = 0

                for _ in range(num_items):
                    chosen_cat = random.choice(cat_weights)
                    chosen_size = random.choice(size_weights)
                    candidates = pizzas_by_cat_and_size.get((chosen_cat, chosen_size), all_pizzas)
                    pizza_obj = random.choice(candidates)

                    qty = random.choices([1, 2], weights=[80, 20])[0]
                    crust = random.choice(crusts)
                    extra = 2.50 if crust == 'Cheese Burst' else 0.00
                    line_price = (float(pizza_obj.price) + extra) * qty
                    order_total += line_price

                    detail = OrderDetail(
                        order=order,
                        pizza=pizza_obj,
                        quantity=qty,
                        crust_type=crust
                    )
                    detail.save()

                order.total_amount = round(order_total, 2)
                order.save()

                # Payment entry
                Payment.objects.create(
                    order=order,
                    payment_method=random.choice(pmethods),
                    payment_status='Completed',
                    amount=order.total_amount
                )

        self.stdout.write(self.style.SUCCESS(f'Successfully seeded {Order.objects.count()} orders across all 12 months with {OrderDetail.objects.count()} details!'))
