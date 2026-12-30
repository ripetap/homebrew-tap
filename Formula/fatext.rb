# typed: false
# frozen_string_literal: true

class Fatext < Formula
  desc "Single-binary CLI client for fatext.com (E2EE messaging, MCP, P2P tunnels)"
  homepage "https://fatext.com"
  version "2.3.3"
  license "MIT"

  on_macos do
    on_arm do
      url "https://fatext.com/dl/fatext-v2.3.3-macos-arm64.tar.gz"
      sha256 "23dcdf95f090451740ddfe376326915da13f0f36c3dd8e1e733991c5aeadb7ee"
    end

    on_intel do
      url "https://fatext.com/dl/fatext-v2.3.3-macos-x64.tar.gz"
      sha256 "280d2e3835195a5561689277907db58545f93b7e3206b82baace863eece49831"
    end
  end

  on_linux do
    on_arm do
      url "https://fatext.com/dl/fatext-v2.3.3-linux-arm64.tar.gz"
      sha256 "a15bb0b169e85d7f0f8fdc6f1d22563b4be66a0aabbdab0e0d88ab3e44d40aea"
    end

    on_intel do
      url "https://fatext.com/dl/fatext-v2.3.3-linux-x64.tar.gz"
      sha256 "a2c930d8286873ade75540b5aee06cf84af4ab5df774b8d2393211af2662c7a9"
    end
  end

  def install
    bin.install "fatext"
  end

  test do
    assert_match version.to_s, shell_output("#{bin}/fatext --version")
  end
end
