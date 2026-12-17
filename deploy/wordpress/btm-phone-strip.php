<?php
/**
 * Plugin Name: BTM phone strip colours
 * Description: Safari on iOS 26+ colours the strip below the page from the page background. At the end of a page,
 *              make it black like the footer. Kept in durban-beach-quality/deploy/wordpress/.
 */
add_action( 'wp_footer', function () {
	?>
<style>html.btm-at-end,html.btm-at-end body{background-color:#000!important}</style>
<script>(function(){var h=document.documentElement;function f(){h.classList.toggle('btm-at-end',window.scrollY+window.innerHeight>=h.scrollHeight-120)}addEventListener('scroll',f,{passive:true});addEventListener('resize',f);f()})();</script>
	<?php
}, 100 );
