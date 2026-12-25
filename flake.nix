{
  description = "Moist Research";
  inputs.nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";
  outputs = { self, nixpkgs }:
    let
      system = "x86_64-linux";
      pkgs = nixpkgs.legacyPackages.${system};
      tools = with pkgs; [ zola python3 gnumake ];
    in {
      devShells.${system}.default = pkgs.mkShell {
        packages = tools ++ (with pkgs; [ git caddy imagemagick nodejs_24 ]);
      };
      packages.${system}.default = pkgs.stdenvNoCC.mkDerivation {
        pname = "moist-research";
        version = "1";
        src = self;
        nativeBuildInputs = tools;
        SSL_CERT_FILE = "${pkgs.cacert}/etc/ssl/certs/ca-bundle.crt";
        buildPhase = "make check";
        installPhase = "cp -r public $out";
      };
    };
}
