// SPDX-License-Identifier: MIT
// The culfw text protocol subset eq3_max speaks, independent of ESPHome: commands
// in, telegrams and answers out, acknowledgements from the receive path.
#pragma once
#include <cstddef>
#include <cstdint>
#include <string>

#include "ack.h"
#include "credit.h"
#include "frame.h"

namespace eq3max {

// Delay between the end of a received telegram and its acknowledgement.
static constexpr uint32_t ACK_DELAY_MS = 20;

struct RadioIo {
  virtual ~RadioIo() = default;
  // Puts a telegram (length byte included) on air, with 1 s wake-up preamble if `wake`.
  virtual bool transmit(const uint8_t *b, size_t n, bool wake) = 0;
  // A line to the connected client, without line end.
  virtual void write_line(const std::string &line) = 0;
};

class Controller {
 public:
  Controller(RadioIo &io, const char *version) : io_(io), version_(version) {}
  // A complete command line without CR/LF. Unknown or malformed lines are ignored.
  void on_line(const std::string &line, uint32_t now_ms);
  // A telegram received with a good CRC; `now_ms` is the end of the packet.
  void on_received(const uint8_t *b, size_t n, uint8_t rssi_raw, uint32_t now_ms);
  // Sends acknowledgements that are due and keeps the credit up to date.
  void loop(uint32_t now_ms);
  // A new client: reports stay off until it sends X21; Za and the table stay.
  void on_session_start() { report_flags_ = 0; }

  uint16_t credit() const { return credit_.value(); }
  const AckTable &table() const { return table_; }
  uint32_t central() const { return central_; }

 private:
  struct PendingAck {
    uint32_t due_ms;
    uint8_t bytes[FRAME_HEADER + ACK_PAYLOAD_MAX];
    size_t len;
  };
  static constexpr size_t PENDING_MAX = 4;
  // A command from eq3_max waits while an acknowledgement is due (its wake-up preamble
  // would hold the acknowledgement back for a second).
  struct HeldSend {
    uint8_t bytes[FRAME_HEADER + MAX_PAYLOAD];
    size_t len;
    bool wake;
  };
  static constexpr size_t HELD_MAX = 4;

  void send_line_(const std::string &hex, bool wake);
  void table_line_(const std::string &line);

  RadioIo &io_;
  const char *version_;
  Credit credit_;
  AckTable table_;
  uint32_t central_{0};
  uint8_t report_flags_{0};
  PendingAck pending_[PENDING_MAX];
  size_t pending_count_{0};
  HeldSend held_[HELD_MAX];
  size_t held_count_{0};
};

}  // namespace eq3max
