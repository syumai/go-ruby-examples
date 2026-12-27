# Limited response parsers for Action Dispatch, not a general DOM implementation.
require "go_services"
require "rexml/document"
module Nokogiri
  module XML
    class Document < REXML::Document
      def self.parse(text) = new(text)
    end
  end
  module HTML4
    class Document
      def self.parse(text) = new(text)
      def initialize(text)
        @html = GoServices.request(op: "parse", html: text).fetch("text")
      end
      def to_html = @html
      alias to_s to_html
      def text = GoServices.request(op: "strip", html: @html).fetch("text")
    end
  end
  HTML = HTML4
end
