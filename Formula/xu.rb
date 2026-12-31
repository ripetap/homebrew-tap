# typed: false
# frozen_string_literal: true

class Xu < Formula
  desc "Systems language with inferred ownership, zero GC, and M:N concurrency"
  homepage "https://xulang.org"
  version "0.21.11"
  license :cannot_represent

  on_macos do
    on_arm do
      url "https://github.com/ripetap/xu/releases/download/v0.21.11/xu-v0.21.11-macos-arm64.tar.gz"
      sha256 "cf79d475dfcab9df58ec0072acd67620ae228d89817c748f17a57e3fbe39c477"
    end

    on_intel do
      url "https://github.com/ripetap/xu/releases/download/v0.21.11/xu-v0.21.11-macos-x64.tar.gz"
      sha256 "c7a642d477fd8ff77dadc100b33b451c176503edbebccd022bd04ab7d44432b1"
    end
  end

  on_linux do
    on_arm do
      url "https://github.com/ripetap/xu/releases/download/v0.21.11/xu-v0.21.11-linux-arm64.tar.gz"
      sha256 "73b0d1f803ecaa36395aaa58bb38a415456acc33cd16c96ae43276cf501c1444"
    end

    on_intel do
      url "https://github.com/ripetap/xu/releases/download/v0.21.11/xu-v0.21.11-linux-x64.tar.gz"
      sha256 "ca0b9c8eb362bcb28f3e4c045c23abc8c391f4ec12914abc221a6b8721caa5e7"
    end
  end

  def install
    libexec.install "bin", "src", "packages", "include", "VERSION", "TARGET", "bundle.json"
    %w[editors examples env.sh].each { |entry| libexec.install entry if File.exist?(entry) }
    doc.install "README.md" if File.exist?("README.md")
    doc.install "LICENSE" if File.exist?("LICENSE")
    include.install_symlink libexec/"include/xu_native.h" if (libexec/"include/xu_native.h").exist?
    %w[xu xu-desktop xu-doc xu-doctor xu-fmt xu-lsp xu-map xu-native xu-phone xu-setup xu-update xu-xacp].each do |tool|
      tool_path = libexec/"bin"/tool
      bin.write_exec_script tool_path if tool_path.exist?
    end
  end

  def caveats
    <<~EOS
      For Homebrew-managed installations, upgrade with `brew upgrade ripetap/tap/xu` instead of `xu update`.
    EOS
  end

  test do
    assert_match version.to_s, shell_output("#{bin}/xu --version")
  end
end
