require "rexml/document"
module Nokogiri
  module XML
    class Document < REXML::Document
      def self.parse(text) = new(text)
    end
  end
end
