# Adapter for the Rails helpers that would otherwise require Loofah/libxml2.
require "go_services"
module Rails
  module HTML
    class Sanitizer
      def self.html5_support? = false
      def self.best_supported_vendor = self
      def self.full_sanitizer = FullSanitizer
      def self.safe_list_sanitizer = SafeListSanitizer
      def self.link_sanitizer = LinkSanitizer
    end

    class SafeListSanitizer
      def sanitize(html, options = {})
        return if html.nil?
        raise NotImplementedError, 'custom HTML policies are unavailable' unless (options.keys - [:attributes]).empty?
        GoServices.request(op: "sanitize", attributes: options[:attributes], html: html.to_s).fetch("text")
      end
      def sanitize_css(_style) = ""
    end

    class FullSanitizer
      def sanitize(html, options = {})
        return if html.nil?
        GoServices.request(op: "strip", html: html.to_s).fetch("text")
      end
    end

    class LinkSanitizer < SafeListSanitizer
      def sanitize(...)
        super&.gsub(%r{</?a(?:\s[^>]*)?>}i, "")
      end
    end
  end
  HTML4 = HTML
  Html = HTML
end
