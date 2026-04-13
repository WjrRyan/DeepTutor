# DeepTutor x OpenMAIC MVP Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add a confirmation-driven classroom intent flow inside the existing DeepTutor chat workspace before creating OpenMAIC classrooms.

**Architecture:** Reuse the existing classroom backend and cards, and add a frontend draft-building + confirmation dialog layer between the assistant action and the `createOpenMAICClassroom` API call. Keep the implementation isolated to the workspace chat surface.

**Tech Stack:** Next.js 16, React 19, TypeScript, existing DeepTutor classroom API routes, FastAPI tests.

---

### Task 1: Add classroom intent draft helpers

**Files:**
- Create: `web/lib/classroom-intent.ts`
- Modify: `web/lib/classroom-api.ts`

- [ ] Define a frontend draft type and helper functions that derive topic/goal/style defaults from a chat snapshot and assistant message.
- [ ] Export a narrow create payload mapper so the workspace page does not hand-build request objects inline.
- [ ] Keep helper logic deterministic and dependency-free.

### Task 2: Add the classroom confirmation UI

**Files:**
- Create: `web/components/chat/home/ClassroomIntentDialog.tsx`

- [ ] Build a lightweight modal/dialog with editable fields for topic, goal, learner level, duration, teaching style, language, and scene toggles.
- [ ] Add disabled/loading states for submit and close actions.
- [ ] Keep the component controlled by props so page-level state remains the single source of truth.

### Task 3: Rewire the workspace classroom flow

**Files:**
- Modify: `web/app/(workspace)/page.tsx`
- Modify: `web/components/chat/home/ChatMessages.tsx`

- [ ] Replace the direct “click -> create classroom” behavior with “click -> open draft dialog”.
- [ ] Submit the confirmed draft through the existing `createOpenMAICClassroom` API helper.
- [ ] Preserve existing classroom list refresh, job refresh, and inline error handling.
- [ ] Keep the action available only for chat-mode assistant responses.

### Task 4: Verify existing backend contract still matches

**Files:**
- Modify if needed: `tests/api/test_classrooms_router.py`
- Modify if needed: `tests/services/test_classroom_service.py`

- [ ] Confirm the frontend still submits a contract the backend accepts.
- [ ] Adjust tests only if the API shape or assumptions need small extensions.

### Task 5: Validation

**Files:**
- No code changes required unless failures appear.

- [ ] Run targeted backend tests for classroom routes/services.
- [ ] Run frontend lint and a production-leaning type/build check if practical.
- [ ] Manually confirm the dialog opens, submits, and creates a classroom job card.
