-- SPDX-License-Identifier: MIT

/-! # The way back never starts a system that has not passed its trial

A model of `cmd_rollback` in `bin/beonux-recovery` without `--slot`, written by hand from the
script. The list is what `list_uki_entries` prints, the oldest version first. A test tries the
script itself with every list of up to three systems. -/

namespace Recovery

/-- What the end of a name says: none, `+0` or `+0-3`, and any other number of tries. -/
inductive State where
  | blessed
  | failed
  | trial
  deriving DecidableEq

/-- A system on the disk: the rank of its version, and its state. -/
structure Slot where
  rank : Nat
  state : State
  deriving DecidableEq

def Slot.isBlessed (slot : Slot) : Bool :=
  slot.state = .blessed

/-- The slot that becomes the first one, or none if the script refuses. -/
def rollback (slots : List Slot) : Option Slot :=
  match slots.filter Slot.isBlessed with
  | [] => none
  | [only] => if slots.length = 1 then none else some only
  | several => several[several.length - 2]?

theorem chosen_of_blessed {slots : List Slot} {chosen : Slot}
    (h : rollback slots = some chosen) : chosen ∈ slots.filter Slot.isBlessed := by
  unfold rollback at h
  split at h
  · cases h
  · next only hf =>
    split at h
    · cases h
    · cases h; simp [hf]
  · exact List.mem_of_getElem? h

/-- What is chosen is on the disk and has passed its trial. -/
theorem chosen_is_there_and_blessed {slots : List Slot} {chosen : Slot}
    (h : rollback slots = some chosen) : chosen ∈ slots ∧ chosen.state = .blessed := by
  have h := List.mem_filter.mp (chosen_of_blessed h)
  exact ⟨h.1, by simpa [Slot.isBlessed] using h.2⟩

/-- Without a system that has passed, it refuses. -/
theorem refused_without_a_blessed_one {slots : List Slot}
    (h : ∀ slot ∈ slots, slot.state ≠ .blessed) : rollback slots = none := by
  cases hr : rollback slots with
  | none => rfl
  | some chosen =>
    have := chosen_is_there_and_blessed hr
    exact absurd this.2 (h chosen this.1)

/-- One system alone has nothing to go back to. -/
theorem refused_for_one_alone (slot : Slot) : rollback [slot] = none := by
  cases hb : slot.isBlessed <;> simp [rollback, hb]

/-- An update keeps two systems (`InstancesMax=2`). If both have passed, the older one is chosen. -/
theorem two_blessed_give_the_older {older newer : Slot} (ho : older.state = .blessed)
    (hn : newer.state = .blessed) : rollback [older, newer] = some older := by
  simp [rollback, Slot.isBlessed, ho, hn]

/-- If only the older one has passed, it is chosen: an update that failed can always be left. -/
theorem a_failed_update_can_be_left {older newer : Slot} (ho : older.state = .blessed)
    (hn : newer.state ≠ .blessed) : rollback [older, newer] = some older := by
  simp [rollback, Slot.isBlessed, ho, hn]

/-- If only the newer one has passed, it is chosen, and so it stays the first one. -/
theorem an_older_failed_one_is_not_chosen {older newer : Slot} (ho : older.state ≠ .blessed)
    (hn : newer.state = .blessed) : rollback [older, newer] = some newer := by
  simp [rollback, Slot.isBlessed, ho, hn]

/-- With two or more that have passed, the way back is never the newest of them. -/
theorem never_the_newest_of_several {slots : List Slot} {chosen : Slot}
    (sorted : slots.Pairwise fun a b => a.rank < b.rank)
    (several : 2 ≤ (slots.filter Slot.isBlessed).length) (h : rollback slots = some chosen) :
    ∃ newer ∈ slots, newer.state = .blessed ∧ chosen.rank < newer.rank := by
  have inner := sorted.filter Slot.isBlessed
  unfold rollback at h
  split at h
  · cases h
  · next hf => simp [hf] at several
  · generalize hb : slots.filter Slot.isBlessed = good at *
    obtain ⟨hi, rfl⟩ := List.getElem?_eq_some_iff.mp h
    have last : good.length - 1 < good.length := by omega
    have from_filter : ∀ slot ∈ good, slot ∈ slots ∧ slot.state = .blessed := by
      intro slot hs
      rw [← hb] at hs
      simpa [Slot.isBlessed] using List.mem_filter.mp hs
    have there := from_filter _ (List.getElem_mem last)
    refine ⟨_, there.1, there.2, ?_⟩
    exact List.pairwise_iff_getElem.mp inner _ _ hi last (by omega)

end Recovery
