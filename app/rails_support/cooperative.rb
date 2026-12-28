# Explicit serial scheduler for Ruby code using join and condition variables.
module GoCooperative
  class Task
    def initialize(*args, &work)
      @fiber = Fiber.new do
        Thread.current[:go_cooperative] = true
        @result = work.call(*args)
      rescue Exception => e
        @error = e
      end
      @fiber.resume
    end

    def alive? = @fiber.alive?
    def status = alive? ? "sleep" : false
    def join(timeout = nil)
      deadline = Process.clock_gettime(Process::CLOCK_MONOTONIC) + timeout if timeout
      while alive?
        return nil if deadline && Process.clock_gettime(Process::CLOCK_MONOTONIC) >= deadline
        @fiber.resume
      end
      raise @error if @error
      self
    end
    def value
      join
      @result
    end
  end
  module Wait
    def wait(mutex, timeout = nil)
      return super unless Thread.current[:go_cooperative]
      mutex.unlock
      begin
        Fiber.yield
      ensure
        mutex.lock
      end
      self
    end
  end
end
Thread::ConditionVariable.prepend(GoCooperative::Wait)
def Thread.new(*args, &work) = GoCooperative::Task.new(*args, &work)
