# typed: false
# frozen_string_literal: true

class Xu < Formula
  desc "Systems language with inferred ownership, zero GC, and M:N concurrency"
  homepage "https://xulang.org"
  version "0.21.15"
  license :cannot_represent

  on_macos do
    on_arm do
      url "https://github.com/ripetap/xu/releases/download/v0.21.15/xu-v0.21.15-macos-arm64.tar.gz"
      sha256 "7f2b9724106212ac1e891d88e13fd38c735bb3c1abbe9888887f496f1a313633"
    end

    on_intel do
      url "https://github.com/ripetap/xu/releases/download/v0.21.15/xu-v0.21.15-macos-x64.tar.gz"
      sha256 "e45befba834c08b9a73687be22935ba84a0361ed911ae98801e3ec3c8246e024"
    end
  end

  on_linux do
    on_arm do
      url "https://github.com/ripetap/xu/releases/download/v0.21.15/xu-v0.21.15-linux-arm64.tar.gz"
      sha256 "a2ce3d746ffda673a1b6745dcb22c38c790402be0b5c079d9da47c2fe4574909"
    end

    on_intel do
      url "https://github.com/ripetap/xu/releases/download/v0.21.15/xu-v0.21.15-linux-x64.tar.gz"
      sha256 "5b3e47ab5defc7549d9053d2f8e1fc48be4cb1b93b3f87849659016165d5f360"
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
