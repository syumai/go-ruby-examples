require 'active_model'
# Other examples may have initialized I18n before Active Model added its locales.
I18n.reload!
class Product
  include ActiveModel::Model
  attr_accessor :name, :price
  validates :name, presence: true
  validates :price, numericality: { greater_than: 0 }
end

product = Product.new(name: 'Coffee', price: -1)
raise if product.valid?
raise product.errors.full_messages.inspect unless product.errors.full_messages == ["Price must be greater than 0"]
puts product.errors.full_messages
product.price = 300
raise unless product.valid?
