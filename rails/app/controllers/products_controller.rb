class ProductsController < ActionController::API
  before_action :find_product, only: [:show, :update, :destroy]
  rescue_from ActiveRecord::RecordNotFound, with: :not_found

  def index
    render json: Product.order(:id).limit(100)
  end

  def create
    save_product(Product.new(product_params), :created)
  end

  def show
    render json: @product
  end

  def update
    @product.assign_attributes(product_params)
    save_product(@product, :ok)
  end

  def destroy
    @product.destroy!
    head :no_content
  end

  private

  def find_product
    @product = Product.find(params[:id])
  end

  def product_params
    params.expect(product: [:name])
  end

  def save_product(product, status)
    if product.save
      render json: product, status: status
    else
      render json: product.errors, status: :unprocessable_content
    end
  end

  def not_found
    render json: { error: "Product not found" }, status: :not_found
  end
end
