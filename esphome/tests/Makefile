# Host tests of the eq3_max_radio core (no ESPHome needed): make -C esphome/tests
CORE := ../components/eq3_max_radio
# The core only: the ESPHome shell (eq3_max_radio.cpp) needs ESPHome.
CORE_SRC := $(addprefix $(CORE)/,hex.cpp frame.cpp credit.cpp ack.cpp controller.cpp cc1101_regs.cpp)
CXX ?= g++
CXXFLAGS := -std=c++17 -Wall -Wextra -Werror -I$(CORE)
SRC := $(CORE_SRC) $(wildcard test_*.cpp)
BIN := build/host_tests

.PHONY: all clean
all: $(BIN)
	./$(BIN)

$(BIN): $(SRC) $(wildcard $(CORE)/*.h) test.h
	@mkdir -p build
	$(CXX) $(CXXFLAGS) -o $@ $(SRC)

clean:
	rm -rf build
