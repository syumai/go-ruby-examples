class BeansController < ActionController::Base
  layout "shelf"
  protect_from_forgery with: :exception
  before_action :find_bean, only: %i[show edit update destroy]
  rescue_from ActiveRecord::RecordNotFound do
    redirect_to root_path, alert: "この豆はすでに削除されています。"
  end

  def index
    @roast = params[:roast].presence_in(Bean::ROASTS.keys)
    @beans = Bean.order(:id)
    @beans = @beans.where(roast: @roast) if @roast
    @query = params[:q].to_s.strip
    if @query.present?
      @beans = @beans.where("name LIKE ? ESCAPE '!'", "%#{Bean.sanitize_sql_like(@query, '!')}%")
    end
  end

  def new
    @bean = Bean.new(roast: "medium", grams: 200)
  end

  def create
    @bean = Bean.new(bean_params)
    if @bean.save
      redirect_to @bean, notice: "豆を登録しました。", status: :see_other
    else
      render :new, status: :unprocessable_content
    end
  end

  def show
  end

  def edit
  end

  def update
    if @bean.update(bean_params)
      redirect_to @bean, notice: "変更を保存しました。", status: :see_other
    else
      render :edit, status: :unprocessable_content
    end
  end

  def destroy
    @bean.destroy!
    redirect_to root_path, notice: "豆を削除しました。", status: :see_other
  end

  private

  def find_bean
    @bean = Bean.find(params[:id])
  end

  def bean_params
    params.expect(bean: %i[name roast grams notes])
  end
end
