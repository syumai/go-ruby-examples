import "./turbo.js"
import { Application, Controller } from "./stimulus.js"

const gramsPerCup = 15

class InventoryController extends Controller {
  static targets = ["grams", "servings", "step", "notes", "counter"]

  connect() {
    this.stepTargets.forEach(button => { button.hidden = false })
    this.refresh()
    this.count()
  }

  subtract() { this.adjust(-gramsPerCup) }
  add() { this.adjust(gramsPerCup) }

  adjust(delta) {
    const input = this.gramsTarget
    const grams = input.valueAsNumber || 0
    input.value = Math.max(Number(input.min), Math.min(Number(input.max), grams + delta))
    this.refresh()
  }

  refresh() {
    const input = this.gramsTarget
    this.servingsTarget.textContent = input.validity.valid
      ? `約${Math.floor(input.valueAsNumber / gramsPerCup)}杯分（1杯 ${gramsPerCup} g）`
      : ""
  }

  count() {
    this.counterTarget.textContent = `${this.notesTarget.value.length} / ${this.notesTarget.maxLength}`
  }
}

Application.start().register("inventory", InventoryController)
