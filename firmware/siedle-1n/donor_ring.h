#pragma once

#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <string>

namespace siedle {

enum class ToneEvent { none, entrance, floor };

// Profiles describe consecutive stable frequency bands bracketed by quiet.
// Classes can share individual tones. Missing or truncated notes must never
// turn one complete profile into the other.
class ToneDecoder {
 public:
  bool configure(const std::string &text) {
    *this = ToneDecoder{};
    const auto split = text.find('/');
    if (split == std::string::npos || !parse(text.substr(0, split), entry_) ||
        !parse(text.substr(split + 1), floor_)) return false;
    for (unsigned a : entry_) {
      for (unsigned b : floor_) {
        if (a && b && a != b && !separate(a, b)) return false;
      }
    }
    if (subsequence(entry_, floor_) || subsequence(floor_, entry_)) return false;
    configured_ = true;
    return true;
  }

  void inhibit() {
    armed_ = false;
    running_ = false;
    quiet_ = 0;
    observed_ = {};
    size_ = stable_ = 0;
    candidate_ = 0;
  }

  ToneEvent sample(float hz, uint32_t now, bool enabled) {
    const auto elapsed = now - previous_;
    previous_ = now;
    if (!enabled || !configured_ || !std::isfinite(hz) || hz < 0 ||
        elapsed < 12 || elapsed > 70) {
      inhibit();
      return ToneEvent::none;
    }
    if (hz == 0) {
      stable_ = 0;
      candidate_ = 0;
      quiet_ = std::min<uint32_t>(250, quiet_ + elapsed);
      if (quiet_ < 250) return ToneEvent::none;
      const auto result = running_ && observed_ == entry_ ? ToneEvent::entrance :
                          running_ && observed_ == floor_ ? ToneEvent::floor : ToneEvent::none;
      inhibit();
      armed_ = true;
      quiet_ = 250;
      return result;
    }
    quiet_ = 0;
    if (!armed_) return ToneEvent::none;
    if (!running_) {
      running_ = true;
      started_ = now;
    }
    if (now - started_ > 4000) {
      inhibit();
      return ToneEvent::none;
    }
    unsigned band = 0;
    for (const auto &profile : {entry_, floor_})
      for (unsigned f : profile)
        if (f && std::abs(hz - f) <= tolerance(f)) band = f;
    if (candidate_ != band || stable_ == 0) {
      candidate_ = band;
      stable_ = 1;
    } else if (stable_ < 3) {
      ++stable_;
    }
    if (stable_ == 3 && (!size_ || observed_[size_ - 1] != band)) {
      if (!band || size_ == observed_.size()) inhibit();
      else observed_[size_++] = band;
    }
    return ToneEvent::none;
  }

 private:
  using Profile = std::array<unsigned, 4>;
  static float tolerance(unsigned f) { return 45.0f + f * 0.02f; }
  static bool separate(unsigned a, unsigned b) {
    return std::abs(static_cast<int>(a) - static_cast<int>(b)) > tolerance(a) + tolerance(b);
  }
  static bool subsequence(const Profile &shorter, const Profile &longer) {
    unsigned matched = 0;
    for (unsigned f : longer) {
      if (!f) break;
      if (f == shorter[matched] && ++matched == shorter.size()) return true;
    }
    return shorter[matched] == 0;
  }
  static bool parse(const std::string &s, Profile &dst) {
    if (s.empty()) return false;
    unsigned n = 0, f = 0;
    for (size_t i = 0; i <= s.size(); ++i) {
      const auto ch = i < s.size() ? s[i] : ',';
      if (ch >= '0' && ch <= '9') {
        f = 10 * f + (ch - '0');
        if (f > 3400) return false;
      } else {
        if (ch != ',' || n == dst.size() || f < 300 || (n && dst[n - 1] == f)) return false;
        for (auto v : dst)
          if (v && v != f && !separate(v, f)) return false;
        dst[n++] = f;
        f = 0;
      }
    }
    return true;
  }
  Profile entry_{}, floor_{}, observed_{};
  bool configured_{false}, armed_{false}, running_{false};
  unsigned size_{0}, stable_{0}, candidate_{0}, quiet_{0};
  uint32_t previous_{0}, started_{0};
};

inline ToneDecoder &tone_decoder() { static ToneDecoder instance; return instance; }

}  // namespace siedle
