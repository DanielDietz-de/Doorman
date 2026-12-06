#include <cassert>
#include <limits>
#include "../../firmware/siedle-1n/call_control.h"
#include "../../firmware/siedle-1n/donor_ring.h"

using siedle::ToneEvent;
struct Trace {
  siedle::ToneDecoder decoder;
  uint32_t now{0};
  explicit Trace(uint32_t start = 0) : now(start) {
    assert(decoder.configure("600,900,1200/1500,1900"));
  }
  ToneEvent feed(float hz, int count = 6, bool enabled = true) {
    auto event = ToneEvent::none;
    for (int i = 0; i < count; ++i) {
      auto next = decoder.sample(hz, now += 25, enabled);
      if (next != ToneEvent::none) { assert(event == ToneEvent::none); event = next; }
    }
    return event;
  }
  ToneEvent sequence(std::initializer_list<float> bands) {
    for (auto band : bands) assert(feed(band) == ToneEvent::none);
    return feed(0, 12);
  }
};

int main() {
  for (auto invalid : {"", "/", "500/500", "600/650", "400,500/1000", "100/500",
                       "500/3500", "500/600,", "/700", "700/", "600,600/1500",
                       "500,700,900,1100,1300/1700", "550/-900", "550/900/1300", "600,900,1200/600,1200", "600,900/600,900,1200"}) {
    siedle::ToneDecoder decoder;
    assert(!decoder.configure(invalid));
  }
  Trace shared;
  assert(shared.decoder.configure("600,900,1200/1200,900"));
  shared.feed(0,15);
  assert(shared.sequence({600,900,1200}) == ToneEvent::entrance);
  assert(shared.sequence({1200,900}) == ToneEvent::floor);
  assert(shared.sequence({600,1200}) == ToneEvent::none);
  Trace t;
  assert(t.sequence({600,900,1200}) == ToneEvent::none); // cold start
  assert(t.sequence({630,890,1180}) == ToneEvent::entrance);
  assert(t.sequence({1510,1870}) == ToneEvent::floor);
  for (auto bands : {std::initializer_list<float>{600,1200}, {1500}, {600,1500,1900},
                     {2500,600,900,1200}, {600,900,1200,2500}, {1200,900,600}}) {
    assert(t.sequence(bands) == ToneEvent::none);
  }
  t.feed(600); t.feed(900, 2); t.feed(1200);
  assert(t.feed(0, 12) == ToneEvent::none);
  t.feed(600); t.feed(0, 12);
  assert(t.sequence({900,1200}) == ToneEvent::none);
  t.feed(600); t.feed(900); t.feed(1200,6,false);
  assert(t.feed(0,12) == ToneEvent::none);
  t.feed(1500, 200);
  assert(t.sequence({1900}) == ToneEvent::none);
  t.feed(600); t.feed(900);
  t.decoder.inhibit(); // short ADC fault entirely between two PCNT callbacks
  assert(t.sequence({1200}) == ToneEvent::none);
  assert(t.sequence({600,900,1200}) == ToneEvent::entrance);
  t.feed(600); t.now += 500;
  assert(t.sequence({900,1200}) == ToneEvent::none);
  t.feed(1500); t.feed(std::numeric_limits<float>::quiet_NaN(),1);
  assert(t.sequence({1900}) == ToneEvent::none);
  Trace wrap(UINT32_MAX-400);
  wrap.feed(0,15);
  assert(wrap.sequence({600,900,1200}) == ToneEvent::entrance);
  // Count integer edges exactly as PCNT does on a generated bench signal.
  // Exercise the subsequent debounce and call-state path with 20 ms ADC polling.
  Trace counted;
  siedle::RingPulse synthetic;
  siedle::Contact entrance;
  siedle::CallControl control;
  double phase = 0;
  auto segment = [&](double hz, unsigned duration) {
    for (unsigned ms = 0; ms < duration; ++ms) {
      phase += hz / 1000;
      ++counted.now;
      if (counted.now % 25 == 0) {
        const auto edges = static_cast<unsigned>(phase);
        phase -= edges;
        const auto event = counted.decoder.sample(edges * 40, counted.now, true);
        if (event == ToneEvent::entrance) synthetic.start(counted.now);
      }
      if (counted.now % 20 == 0 && entrance.sample(synthetic.sample(counted.now), counted.now))
        control.ring(counted.now);
    }
  };
  segment(0, 500);
  segment(1510, 150); segment(1890, 150); segment(0, 500);
  assert(!control.answer(counted.now));
  segment(611, 150); segment(913, 150); segment(1191, 150); segment(0, 500);
  assert(control.phase() == siedle::CallControl::Phase::ringing);
  assert(!control.request_release(counted.now));
  assert(control.answer(counted.now));
  assert(!control.request_release(counted.now));
  siedle::RingPulse pulse;
  assert(!pulse.sample(1));
  pulse.start(UINT32_MAX-100);
  assert(pulse.sample(100));
  assert(!pulse.sample(199));
}
