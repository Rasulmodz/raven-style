RAVEN STYLE V5
- New modern light grey/white + cobalt blue design.
- Customers can add products to cart OR use BUY NOW to go directly to checkout without adding to cart.
- Direct checkout creates an order and decrements stock after order submission.
- Existing account, admin, product and category management preserved.
- Keep raven.db and static/uploads when updating.
Install in Termux:
  cd ~/storage/downloads
  unzip -o RAVEN_STYLE_website_v5.zip -d ~/
  cd ~/raven_style
  export ADMIN_PASSWORD='your-admin-password'
  export SECRET_KEY='your-long-random-secret'
  python app.py
