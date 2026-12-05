# v031 — cover the cabin establishing hold

36-frame (1.5s) centered dissolves57→58 at4774 and58→59 at4840. Dissolve windows4756–4792 and4822–4858; clean cabin-only span30frames (1.25s). Both neighboring performances overlap cabin by18frames. Cut positions and all selected source trims unchanged. Transition renderer now respects cabin48→66-frame retiming instead of treating it as normal speed. v030 retained. No cleanup.

Validation: retimed cabin transition decode matches all66 displayed cabin frames byte-for-byte at320x180, and tail window48–84 matches continuous decode. Transition samples inspected. v030 hallway sequence approved by user before this change.
