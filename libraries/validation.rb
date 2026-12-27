require 'active_model'
class Product
  include ActiveModel::Model
  attr_accessor :name, :price
  validates :name, presence: true
  validates :price, numericality: { greater_than: 0 }
end

product = Product.new(name: 'Coffee', price: -1)
raise if product.valid?
puts product.errors.full_messages
product.price = 300
raise unless product.valid?
