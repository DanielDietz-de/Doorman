#pragma once

#include <cstdint>

namespace siedle {

enum class Level { fault, idle, active };
inline Level decode_voltage(float v) {
  if (v >= 0.44f && v <= 0.67f) return Level::idle;
  if (v >= 0.74f && v <= 1.00f) return Level::active;
  return Level::fault;
}

class RingPulse {
 public:
  void start(uint32_t now) { since_ = now; active_ = true; }
  void clear() { active_ = false; }
  bool sample(uint32_t now) {
    if (now - since_ >= 300) clear();
    return active_;
  }
 private:
  uint32_t since_{0};
  bool active_{false};
};

inline RingPulse &donor_entrance() { static RingPulse pulse; return pulse; }
inline RingPulse &donor_floor() { static RingPulse pulse; return pulse; }

// Starts unarmed after boot or an I2C error. A stable idle level arms the
// next active edge, including when a contact was held during power-up.
class Contact {
 public:
  bool sample(bool active, uint32_t now) {
    if (!seen_ || active != candidate_) {
      seen_ = true;
      candidate_ = active;
      since_ = now;
    }
    if (now - since_ < (active ? 40U : 80U)) return false;
    stable_ = active;
    if (!active) {
      armed_ = true;
      return false;
    }
    const bool edge = armed_;
    armed_ = false;
    return edge;
  }
  bool active() const { return stable_; }
  void reset() { *this = Contact{}; }
 private:
  bool seen_{false}, candidate_{false}, stable_{false}, armed_{false};
  uint32_t since_{0};
};

inline Contact &entrance_input() { static Contact input; return input; }
inline Contact &floor_input() { static Contact input; return input; }

class CallControl {
 public:
  enum class Phase { idle, ringing, dialing, talking };

  void reset() { *this = CallControl{}; }
  Phase phase() const { return phase_; }
  bool talking() const { return phase_ == Phase::talking; }

  // The intake calls ring() only on a fresh entrance-contact edge.
  void ring(uint32_t now) {
    if (phase_ == Phase::idle) {
      phase_ = Phase::ringing;
      started_ = now;
    }
  }

  bool answer(uint32_t now) {
    if (expired(now) || phase_ != Phase::ringing) return false;
    phase_ = Phase::dialing;
    return true;
  }

  bool media_connected(uint32_t now) {
    if (expired(now) || phase_ != Phase::dialing) return false;
    phase_ = Phase::talking;
    started_ = now;
    return true;
  }

  bool request_release(uint32_t now) {
    if (expired(now) || !talking() || released_) return false;
    released_ = true;
    return true;
  }

  bool expired(uint32_t now) const {
    if (phase_ == Phase::idle) return false;
    const uint32_t limit = talking() ? 120000U : 25000U;
    return now - started_ >= limit;
  }

 private:
  Phase phase_{Phase::idle};
  uint32_t started_{0};
  bool released_{false};
};

inline CallControl &controller() {
  static CallControl instance;
  return instance;
}

}  // namespace siedle
