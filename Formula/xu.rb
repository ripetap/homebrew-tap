# typed: false
# frozen_string_literal: true

class Xu < Formula
  desc "Systems language with inferred ownership, zero GC, and M:N concurrency"
  homepage "https://xulang.org"
  version "0.21.8"
  license :cannot_represent

  on_macos do
    on_arm do
      url "https://github.com/ripetap/xu/releases/download/v0.21.8/xu-v0.21.8-macos-arm64.tar.gz"
      sha256 "b08dc30c5275ca5828537b980b38966618165bdf6822f250c80e02de1dc73c05"
    end

    on_intel do
      url "https://github.com/ripetap/xu/releases/download/v0.21.8/xu-v0.21.8-macos-x64.tar.gz"
      sha256 "fe6fae99731008b6ab38cfb7220e07dc088642d35e5f76ddd4c6229b94c0b214"
    end
  end

  on_linux do
    on_arm do
      url "https://github.com/ripetap/xu/releases/download/v0.21.8/xu-v0.21.8-linux-arm64.tar.gz"
      sha256 "eee70403c9ec603fc2570926be9902df04761eed578bc3b53bf71e0278c84d10"
    end

    on_intel do
      url "https://github.com/ripetap/xu/releases/download/v0.21.8/xu-v0.21.8-linux-x64.tar.gz"
      sha256 "0af4f8f989765192c7a37de0dfff52e5a4c9bd531f2928e60554683e5ed298bc"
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
