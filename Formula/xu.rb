# typed: false
# frozen_string_literal: true

class Xu < Formula
  desc "Systems language with inferred ownership, zero GC, and M:N concurrency"
  homepage "https://xulang.org"
  version "0.21.13"
  license :cannot_represent

  on_macos do
    on_arm do
      url "https://github.com/ripetap/xu/releases/download/v0.21.13/xu-v0.21.13-macos-arm64.tar.gz"
      sha256 "980b299890acfcc57fea33e7bc2fcc960c1f52c482196ad1fcfb3ce8d3419b11"
    end

    on_intel do
      url "https://github.com/ripetap/xu/releases/download/v0.21.13/xu-v0.21.13-macos-x64.tar.gz"
      sha256 "fae7cfe96248f953bc6141a6650900858678990bfb2648feb2caa92f0adb91e2"
    end
  end

  on_linux do
    on_arm do
      url "https://github.com/ripetap/xu/releases/download/v0.21.13/xu-v0.21.13-linux-arm64.tar.gz"
      sha256 "491978766ac4a8c9aa7ef21b934d0db99b66ae4070946b3362a78707a653e3a2"
    end

    on_intel do
      url "https://github.com/ripetap/xu/releases/download/v0.21.13/xu-v0.21.13-linux-x64.tar.gz"
      sha256 "4d5bda78e33b6dcbffebc61e543bb272ac865fd2273857304b9073edfea1b5f3"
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
