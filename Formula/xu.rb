# typed: false
# frozen_string_literal: true

class Xu < Formula
  desc "Systems language with inferred ownership, zero GC, and M:N concurrency"
  homepage "https://xulang.org"
  version "0.21.12"
  license :cannot_represent

  on_macos do
    on_arm do
      url "https://github.com/ripetap/xu/releases/download/v0.21.12/xu-v0.21.12-macos-arm64.tar.gz"
      sha256 "d5d66241fd1b07655cc449977e213bb1213c3d3bddbb9f0dd3f726ac0ed2bf65"
    end

    on_intel do
      url "https://github.com/ripetap/xu/releases/download/v0.21.12/xu-v0.21.12-macos-x64.tar.gz"
      sha256 "d80ad4ed7f239ab6247e5a17f8084805a2315f2ae75bf0b9632598b43220a819"
    end
  end

  on_linux do
    on_arm do
      url "https://github.com/ripetap/xu/releases/download/v0.21.12/xu-v0.21.12-linux-arm64.tar.gz"
      sha256 "8b251368b9d8db4515284c536c675a7fbc24edf59754badad703bc4f138e0b68"
    end

    on_intel do
      url "https://github.com/ripetap/xu/releases/download/v0.21.12/xu-v0.21.12-linux-x64.tar.gz"
      sha256 "f4b505f94662b2e460af2dbc39172e06bc1da4daeb1e0349f631ad094fefd11b"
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
