#include "../../firmware/siedle-1n/call_control.h"

#include "../../firmware/siedle-1n/vendor/esphome/components/voip_stack/door_dialog_policy.h"

#include <cassert>
#include <limits>

using siedle::CallControl;

int main() {
  using esphome::voip_stack::authorized_door_dialog;
  using esphome::voip_stack::recent_bidirectional_audio;
  const auto dialog = [](const char *actual_id, const char *caller, const char *dialed,
                         const char *connected, bool tx, bool rx) {
    return authorized_door_dialog(true, "call1", actual_id, "station", caller, "operator",
                                  dialed, connected, tx, rx);
  };
  assert(dialog("call1", "station", "operator", "operator", true, true));
  assert(!dialog("call2", "station", "operator", "operator", true, true));
  assert(!dialog("call1", "foreign", "operator", "operator", true, true));
  assert(!dialog("call1", "station", "foreign", "operator", true, true));
  assert(!dialog("call1", "station", "operator", "redirect", true, true));
  assert(!dialog("call1", "station", "operator", "operator", false, true));
  assert(!dialog("call1", "station", "operator", "operator", true, false));
  assert(!recent_bidirectional_audio(2800, true, 2799, 4, 2, 800));
  assert(!recent_bidirectional_audio(2800, true, 800, 4, 2, 2799));
  assert(!recent_bidirectional_audio(2800, false, 2799, 4, 2, 2799));
  assert(!recent_bidirectional_audio(2800, true, 2799, 2, 2, 2799));
  assert(recent_bidirectional_audio(2800, true, 2799, 4, 2, 801));
  assert(recent_bidirectional_audio(15, true, UINT32_MAX-10U, 0, UINT32_MAX, UINT32_MAX-1U));
  using siedle::Level;
  assert(siedle::decode_voltage(0) == Level::fault);
  assert(siedle::decode_voltage(0.55f) == Level::idle);
  assert(siedle::decode_voltage(0.87f) == Level::active);
  assert(siedle::decode_voltage(1.18f) == Level::fault);
  assert(siedle::decode_voltage(std::numeric_limits<float>::quiet_NaN()) == Level::fault);
  siedle::Contact contact;
  assert(!contact.sample(true, 0) && !contact.sample(true, 100));
  assert(!contact.sample(false, 101) && !contact.sample(false, 181));
  assert(!contact.sample(true, 182) && !contact.sample(false, 194));
  assert(!contact.sample(true, 205) && contact.sample(true, 245));
  assert(!contact.sample(true, 300));
  contact.reset();
  assert(!contact.sample(true, 500) && !contact.sample(true, 900));
  assert(!contact.sample(false, 1000) && !contact.sample(false, 1080));
  assert(!contact.sample(true, 1100) && contact.sample(true, 1140));
  CallControl c;
  const auto start = std::numeric_limits<uint32_t>::max() - 15000;
  assert(!c.request_release(start) && !c.media_connected(start) && !c.answer(start));
  c.ring(start);
  c.ring(start + 24000U);
  assert(!c.answer(start + 25000U));
  assert(c.expired(start + 25000U));
  c.reset();
  c.ring(start);
  assert(c.answer(start + 24000U));
  assert(!c.media_connected(start + 25000U));
  c.reset();
  c.ring(start);
  assert(c.answer(start + 10U));
  assert(!c.answer(start + 11U));
  assert(!c.request_release(start + 12U));
  assert(c.media_connected(start + 13U));
  assert(c.request_release(start + 14U));
  assert(!c.request_release(start + 15U));
  c.reset();
  c.ring(start);
  assert(c.answer(start + 10U));
  const uint32_t media_start = start + 13U;
  assert(c.media_connected(media_start));
  assert(!c.expired(media_start + 119999U));
  assert(c.expired(media_start + 120000U));
  assert(!c.request_release(media_start + 120000U));
  c.reset();
  assert(!c.talking() && !c.request_release(start + 120014U));
  c.ring(0);
  assert(c.answer(100) && c.media_connected(200));
  c.reset();
  assert(!c.request_release(300) && !c.answer(300));
}
