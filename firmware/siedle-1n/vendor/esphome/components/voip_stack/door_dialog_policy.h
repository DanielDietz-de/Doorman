#pragma once

#include <cstdint>
#include <string>

namespace esphome::voip_stack {

inline bool authorized_door_dialog(bool in_call, const std::string &expected_id,
                                   const std::string &call_id, const std::string &local_route,
                                   const std::string &caller, const std::string &expected_target,
                                   const std::string &dialed_target, const std::string &connected_target,
                                   bool tx_valid, bool rx_valid) {
  return in_call && !expected_id.empty() && expected_id == call_id && !local_route.empty() &&
         caller == local_route && !expected_target.empty() && dialed_target == expected_target &&
         connected_target == expected_target && tx_valid && rx_valid;
}

inline bool recent_bidirectional_audio(uint32_t now, bool received, uint32_t last_rx,
                                       uint32_t tx_count, uint32_t baseline, uint32_t last_tx) {
  return received && tx_count != baseline && now - last_rx < 2000U && now - last_tx < 2000U;
}

}  // namespace esphome::voip_stack
