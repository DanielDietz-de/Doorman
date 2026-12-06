#include "../../firmware/siedle-1n/call_control.h"

#include <cassert>
#include <limits>

using siedle::CallControl;

int main() {
  using siedle::Level;
  assert(siedle::decode_voltage(0) == Level::fault);
  assert(siedle::decode_voltage(1.46f) == Level::idle);
  assert(siedle::decode_voltage(2.60f) == Level::active);
  assert(siedle::decode_voltage(3.13f) == Level::fault);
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
  assert(!c.request_release(start + 120013U));
  assert(c.expired(start + 120013U));
  c.reset();
  assert(!c.talking() && !c.request_release(start + 120014U));
  c.ring(0);
  assert(c.answer(100) && c.media_connected(200));
  c.reset();
  assert(!c.request_release(300) && !c.answer(300));
}
