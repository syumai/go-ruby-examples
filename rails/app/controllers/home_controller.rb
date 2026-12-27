class HomeController < ActionController::Base
  def index
    render json: {framework: "rails", message: "Hello, #{params.fetch(:name, "Ruby")}!"}
  end

  def visits
    session[:visits] = session.fetch(:visits, 0) + 1
    render json: { visits: session[:visits] }
  end

  def show
    @name = params[:name]
  end
end
