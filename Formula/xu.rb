# typed: false
# frozen_string_literal: true

class Xu < Formula
  desc "Systems language with inferred ownership, zero GC, and M:N concurrency"
  homepage "https://xulang.org"
  version "0.21.10"
  license :cannot_represent

  on_macos do
    on_arm do
      url "https://github.com/ripetap/xu/releases/download/v0.21.10/xu-v0.21.10-macos-arm64.tar.gz"
      sha256 "71277180efd69ebf6441a26489f894c360fe14fcd684f2c38b80f391072aa1d9"
    end

    on_intel do
      url "https://github.com/ripetap/xu/releases/download/v0.21.10/xu-v0.21.10-macos-x64.tar.gz"
      sha256 "e27c0330528c5011652f962ed5f59016a6eda0eecbe4d14758ec3d52d2b3d42a"
    end
  end

  on_linux do
    on_arm do
      url "https://github.com/ripetap/xu/releases/download/v0.21.10/xu-v0.21.10-linux-arm64.tar.gz"
      sha256 "2ea2366769bb8f1544568e5474e375fe705a3dbe258868b5b0f59f287fb40183"
    end

    on_intel do
      url "https://github.com/ripetap/xu/releases/download/v0.21.10/xu-v0.21.10-linux-x64.tar.gz"
      sha256 "87857f3b215e77e8ced24823cee98dd56bb50abe31a56c7dcb03b3ee6353aff5"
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
