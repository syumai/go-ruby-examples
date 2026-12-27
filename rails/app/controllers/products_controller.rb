class ProductsController < ActionController::API
  def create
    product = Product.new(params.expect(product: [:name]))
    if product.save
      render json: product, status: :created
    else
      render json: product.errors, status: :unprocessable_content
    end
  end

  def show
    render json: Product.find(params[:id])
  end
end
