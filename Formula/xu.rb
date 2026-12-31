# typed: false
# frozen_string_literal: true

class Xu < Formula
  desc "Systems language with inferred ownership, zero GC, and M:N concurrency"
  homepage "https://xulang.org"
  version "0.21.9"
  license :cannot_represent

  on_macos do
    on_arm do
      url "https://github.com/ripetap/xu/releases/download/v0.21.9/xu-v0.21.9-macos-arm64.tar.gz"
      sha256 "5c117c1020dd94fbe29c24adcc72ae80211401f50a09d5f752d17133f47a1120"
    end

    on_intel do
      url "https://github.com/ripetap/xu/releases/download/v0.21.9/xu-v0.21.9-macos-x64.tar.gz"
      sha256 "7ea118e02009def698ac99019235da5043f3fc8812ea93fa4d9e7567b2658a60"
    end
  end

  on_linux do
    on_arm do
      url "https://github.com/ripetap/xu/releases/download/v0.21.9/xu-v0.21.9-linux-arm64.tar.gz"
      sha256 "0812feb8b55c7a4d77f9424cfdd42efd4a10924d8d8da38172e6756e245da4ba"
    end

    on_intel do
      url "https://github.com/ripetap/xu/releases/download/v0.21.9/xu-v0.21.9-linux-x64.tar.gz"
      sha256 "c9751f16dd94f2b870b0954179042983ef9f1b548439df0312dfefd30864070b"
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
